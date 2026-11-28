# Dify Text-to-SQL 工作流配置指南

> 本指南配套文件（都在 `D:\10230\桌面\diabetes-assistant\dify-assets\` 目录）：
> - `数据库表结构.md` → 上传到 Dify 知识库
> - `diabetes_db_tool.json` → 粘贴创建自定义工具

**准备工作（已完成，不用管）**：后端已新增只读 SQL 接口 `/api/text2sql/query`（仅允许 SELECT/SHOW/DESCRIBE/EXPLAIN，杜绝删改），实测通过。

---

## 第 1 步：创建知识库「数据库表结构」

1. Dify 左侧栏点 **「知识库」→「创建知识库」**
2. 知识库名称填：`数据库表结构`，点下一步
3. 「导入文件」：点击上传，选择
   `D:\10230\桌面\diabetes-assistant\dify-assets\数据库表结构.md`
4. 分段设置：选 **「自动分段与清洗」**，下一步
5. **嵌入模型：一定选 `nomic-embed-text`**（就是刚才加的那个），保存并处理
6. 等它处理完（绿色打勾）即可

## 第 2 步：创建自定义工具「diabetes_db」

> ⚠️ 如果你的 Dify 主菜单里**没有「工具」页**（新版 Dify 把工具整合进了插件/Skills），**直接跳过本步**，工作流的数据库节点改用「HTTP 请求」节点（见下方 ⑦ 的备选方案），不需要自定义工具。

1. 左侧栏点 **「工具」→「创建自定义工具」**
2. 导入方式选 **「OpenAPI schema」**
3. 用记事本打开 `diabetes_db_tool.json`，全选复制，粘贴到弹窗里
4. 工具名称填：`diabetes_db`，保存
   - 如果有鉴权配置页，选 **「无鉴权 / None」**（我们的接口不需要密钥）
   - API 地址会自动识别为 `http://host.docker.internal:5000`

## 第 3 步：填工作流节点

进入你的 Chatflow 应用 → 编排 → 打开工作流，按下面逐节点配置。

### ① 开始节点（确认即可）
- 已有输入变量 `intention`（String，必填）→ 不用改

### ② 简化意图（LLM 节点）
| 配置项 | 值 |
|---|---|
| 模型 | `deepseek-chat`（DeepSeek 供应商，已配置好） |
| 系统提示词 | 见下方代码块 |
| 用户提示词 | 插入变量「开始 → intention」 |

```
你是查询意图理解助手。把用户的问题改写成一句简洁、明确、可直接用于数据查询的意图描述。只输出改写后的句子，不要任何解释、前缀或引号。
```

### ③ 知识检索（Knowledge Retrieval 节点）
| 配置项 | 值 |
|---|---|
| 查询变量 | 插入「简化意图」的输出变量 |
| 数据集 | 选第 1 步创建的 **数据库表结构** |
| TopK | 5 |
| Score 阈值 | 0.3（可不填） |

### ④ 处理检索知识（代码节点）
- 输入变量：`retrieval_chunks`（类型 array，选「知识检索」的输出 result）
- 输出变量：`schema_text`（String）
- 代码：见下方代码块

```python
def main(retrieval_chunks: list) -> dict:
    parts = []
    for chunk in retrieval_chunks:
        title = chunk.get('title', '')
        content = chunk.get('content', '')
        parts.append(f'【{title}】\n{content}')
    schema_text = '\n\n'.join(parts) if parts else '（未检索到表结构信息）'
    return {'schema_text': schema_text}
```

### ⑤ LLM（生成 SQL 的节点）
| 配置项 | 值 |
|---|---|
| 模型 | `deepseek-chat` |
| 系统提示词 | 见下方代码块（插入变量「处理检索知识 → schema_text」和「开始 → intention」） |
| 用户提示词 | 留空或不填 |

```
你是 MySQL 数据库查询专家。根据【数据库表结构】和【用户问题】，生成一条只读 SQL 查询语句。

要求：
1. 只输出 SQL，用 ```sql 代码块包裹，不要任何解释
2. 只能使用 SELECT / SHOW / DESCRIBE 等只读语句，禁止 INSERT / UPDATE / DELETE / DROP / ALTER
3. 表名、字段名必须与表结构完全一致
4. 数据统计类问题优先使用聚合函数（COUNT / AVG / MAX / MIN / GROUP BY）
5. 如果用户问题无法用 SQL 回答，输出：SELECT '无法回答' AS answer;

【数据库表结构】
{{#schema_text#}}

【用户问题】
{{#intention#}}
```

### ⑥ 提取SQL（代码节点）
- 输入变量：`llm_output`（String，选「LLM」节点的文本输出 answer）
- 输出变量：`sql`（String）
- 代码：见下方代码块

```python
import re

def main(llm_output: str) -> dict:
    m = re.search(r'```sql\s*(.*?)\s*```', llm_output, re.DOTALL)
    sql = m.group(1).strip() if m else llm_output.strip()
    # 去掉结尾分号和多余空白，防止多语句注入
    sql = sql.rstrip(';').strip()
    return {'sql': sql}
```

### ⑦ DATABASE_WORKFLOW（执行 SQL 的节点）

**方案 A（有「工具」页，推荐）：工具节点**
| 配置项 | 值 |
|---|---|
| 工具 | 选第 2 步创建的 **diabetes_db** |
| 参数 sql | 插入「提取SQL → sql」 |

**方案 B（没有「工具」页，用 HTTP 节点替代）**：
1. 在画布里**删除**原来的 DATABASE_WORKFLOW 节点
2. 点画布空白处的 **「+」→ 节点「HTTP 请求」**（分类在「实用工具/工具」下）
3. 配置：
   - **方法**：POST
   - **URL**：`http://host.docker.internal:5000/api/text2sql/query`
   - **请求头**：`Content-Type: application/json`
   - **请求体（Body）**：
     ```json
     {"sql": "{{#提取SQL.sql#}}"}
     ```
     （sql 值点击插入变量，选「提取SQL → sql」）
   - **响应类型**：JSON
4. 连接：提取SQL → HTTP 请求 → 结束

### ⑧ 结束节点
- 输出变量 `database`：
  - 方案 A（工具节点）：选「DATABASE_WORKFLOW」节点的 **result**（text）
  - 方案 B（HTTP 节点）：选「HTTP 请求」节点的 **body**（JSON 文本，包含 data.columns 和 data.rows）

---

## 第 4 步：发布并测试

1. 右上角 **「发布」**（或「更新」）→ 发布成功
2. 在工作流右上角「运行」调试面板输入测试问题（如 `总共有多少用户？`），点运行
3. 或告诉我一声，我直接调 API 帮你端到端测

**测试问题示例**：
- 「数据库里有多少个注册用户？」
- 「谁的血糖记录最多？」
- 「本周有多少人打卡？」

## 常见问题

- **LLM 节点报模型未配置** → 模型下拉换成 `deepseek-chat`（DeepSeek 已在 Dify 配置好）
- **工具节点报「未找到工具」** → 第 2 步没保存成功，回到工具页确认 `diabetes_db` 存在
- **知识检索报「数据集未找到」** → 第 1 步的知识库名称必须严格叫 `数据库表结构`，或回到节点重新选
- **提示 host.docker.internal 连不上 5000** → 确认后端已启动（双击 `启动后端.bat`），且窗口没报错
