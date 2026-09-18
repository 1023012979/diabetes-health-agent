# Dify 集成说明

本项目已完整集成 Dify 平台，支持通过 Dify API 调用 AI 服务。

## 配置方式

### 1. 环境变量配置

在 `.env` 文件中配置：

```bash
# 切换到 Dify 模式
LLM_PROVIDER=dify

# Dify API 配置
DIFY_API_KEY=your-dify-api-key
DIFY_API_BASE=http://your-dify-instance/v1
DIFY_USER_ID=diabetes-assistant-user
```

### 2. 获取 Dify API Key

1. 登录 Dify 平台
2. 进入你的应用
3. 点击左侧「访问 API」
4. 复制 API 密钥

### 3. 支持的 AI 功能

接入 Dify 后，以下功能将自动使用 Dify 模型：

- **AI 健康助手对话** - `/api/chat`
- **医生咨询** - `/api/chat?chatType=doctor`
- **糖尿病风险评估** - `/api/assess`
- **个性化方案生成** - `/api/plan`

## 架构说明

```
前端 → Flask 后端 → Dify API → 大模型
```

后端代码中 `deepseek_client.py` 模块已统一封装 LLM 调用：
- `LLM_PROVIDER=dify` 时调用 Dify 平台
- `LLM_PROVIDER=mock` 时使用本地模拟回复（默认）

## 切换模式

| 模式 | 说明 | 需要什么 |
|------|------|---------|
| `mock` | 本地模拟回复 | 无 |
| `dify` | 调用 Dify 平台 | Dify 实例 + API Key |
| `deepseek` | 调用 DeepSeek API | DeepSeek API Key |
| `ollama` | 调用本地 Ollama | 本地 Ollama 服务 |

## 示例

```python
from deepseek_client import chat_with_ai

# Dify 模式下自动调用 Dify API
response = chat_with_ai("我最近血糖偏高怎么办？")
print(response)
```
