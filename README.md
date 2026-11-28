# 糖尿病预治智能助手

基于 Flask + DeepSeek/Ollama 大模型的糖尿病预治管理平台，提供健康评估、方案定制、生活打卡、AI 健康咨询等功能。

## 项目特性

- **健康风险评估**：基于中国糖尿病风险评分表（CDRS），科学评估糖尿病风险
- **个性化方案生成**：根据用户健康数据，生成定制化饮食和运动方案
- **生活打卡**：支持 6 项健康打卡，数据统计和趋势分析
- **AI 健康助手**：24 小时在线，解答糖尿病相关问题
- **医师咨询**：模拟专业医师在线问诊
- **多 LLM 支持**：支持本地 Ollama、DeepSeek API、本地模拟三种模式

## 技术栈

### 前端
- HTML5 + CSS3 + JavaScript (ES6+)
- Tailwind CSS
- Font Awesome
- Swiper.js

### 后端
- Python 3.11+
- Flask 3.0
- MySQL 8（用户、健康档案、打卡、对话等数据存储）
- Gunicorn（生产部署）

### AI 模型
- Ollama（本地部署，免费）
- DeepSeek API（在线调用）
- 本地模拟数据（离线可用）

## 快速开始

> 数据库要求：本机已安装 MySQL 8。连接参数通过环境变量 MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PASSWORD / MYSQL_DB 配置（默认 127.0.0.1:3306、用户 oot、库 diabetes_assistant），首次启动后端会自动建库建表并写入演示账号。

### 方式一：本地开发运行

#### 1. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 2. 配置环境变量（可选）
```bash
cp .env.example .env
# 编辑 .env 文件，根据需要配置
```

#### 3. 启动后端服务
```bash
cd backend
python app.py
```

后端服务将在 http://localhost:5000 启动

#### 4. 启动前端
直接打开项目根目录的 `index.html` 文件，或者用本地服务器：
```bash
# 在项目根目录执行
python -m http.server 8000
# 浏览器访问 http://localhost:8000
```

### 方式二：Docker 部署

#### 1. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件
```

#### 2. 启动服务
```bash
docker-compose up -d
```

#### 3. 访问服务
- 前端：http://localhost:8080
- 后端 API：http://localhost:5000

## 配置说明

### LLM 提供商配置

通过环境变量 `LLM_PROVIDER` 切换：

| 模式 | 说明 | 配置 |
|------|------|------|
| `mock` | 本地模拟，无需任何外部服务 | 默认模式 |
| `ollama` | 本地 Ollama 模型，免费 | 需安装 Ollama 并拉取模型 |
| `deepseek` | DeepSeek 在线 API | 需要 API Key |

#### Ollama 模式配置
```bash
LLM_PROVIDER=ollama
OLLAMA_API_BASE=http://localhost:11434/v1
OLLAMA_MODEL=qwen2.5:7b
```

#### DeepSeek 模式配置
```bash
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-your-api-key
DEEPSEEK_MODEL=deepseek-chat
```

## API 文档

### 首页数据
- `GET /api/home` - 获取首页轮播图、医生、文章、糖尿病类型

### 用户认证
- `POST /api/auth/register` - 注册
  ```json
  {
    "username": "用户名",
    "password": "密码"
  }
  ```
- `POST /api/auth/login` - 登录
  ```json
  {
    "username": "用户名",
    "password": "密码"
  }
  ```

### 健康档案
- `GET /api/profile/<username>` - 获取健康档案
- `POST /api/profile/<username>` - 保存健康档案

### 风险评估
- `POST /api/assess` - 糖尿病风险评估
  ```json
  {
    "username": "user",
    "age": 45,
    "gender": "male",
    "height": 175,
    "weight": 80,
    "waistline": 90,
    "systolicPressure": 135,
    "familyHistory": "yes"
  }
  ```

### 方案生成
- `POST /api/plan` - 生成个性化饮食运动方案
- `GET /api/plan/<username>` - 获取最新方案

### 打卡
- `POST /api/checkin` - 打卡
- `POST /api/checkin/cancel` - 取消打卡
- `GET /api/checkin/<username>/<date>` - 获取某日打卡列表
- `GET /api/checkin/stats/<username>` - 获取打卡统计
- `GET /api/checkin/history/<username>?days=7` - 获取打卡历史

### AI 对话
- `POST /api/chat` - 发送消息
- `GET /api/chat/history/<username>?type=ai` - 获取对话历史
- `POST /api/chat/clear` - 清空对话记录

### 健康检查
- `GET /api/health` - 服务健康检查

## 演示账号

- 普通用户：`user` / `user123`
- 管理员：`admin` / `admin123`
- 数据统计看板演示数据：`python backend/seed_demo_data.py` 生成，`python backend/seed_demo_data.py --clear` 删除

## 项目结构

```
diabetes-assistant/
├── index.html              # 主入口
├── login.html              # 登录注册页
├── README.md               # 项目说明
├── docker-compose.yml      # Docker 编排
├── nginx.conf              # Nginx 配置
├── .env.example            # 环境变量示例
├── backend/                # 后端服务
│   ├── app.py              # Flask 主应用
│   ├── config.py           # 配置管理
│   ├── database.py         # 数据库操作
│   ├── deepseek_client.py  # LLM 客户端
│   ├── requirements.txt     # Python 依赖
│   ├── Dockerfile          # 后端镜像构建
│   ├── images/             # 静态图片
│   └── README.md           # 后端说明
├── css/                    # 全局样式
├── js/                     # 全局脚本
│   ├── config.js           # 前端配置
│   ├── api.js               # API 封装
│   ├── mock-data.js         # 模拟数据
│   └── ...
├── lib/                    # 第三方库
├── main/                   # 首页模块
├── scheme/                 # 方案定制
├── lifeadvice/             # 生活打卡
├── ai/                     # AI 助手
├── mine/                   # 个人中心
└── userinfo/               # 个人信息
```

## 核心算法说明

### 中国糖尿病风险评分表（CDRS）

评分范围 0-51 分：
- ≥25 分：高风险
- 15-24 分：中风险
- <15 分：低风险

评分指标：
- 年龄（20-74岁）
- 体质指数（BMI）
- 腰围
- 收缩压
- 糖尿病家族史
- 性别

## 开发说明

### 本地开发
```bash
# 启动后端（开发模式，自动重载）
cd backend
python app.py

# 启动前端静态服务器
python -m http.server 8000
```

### 生产部署
```bash
# 使用 Gunicorn 启动
cd backend
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app

# 或使用 Docker
docker-compose up -d
```

## 注意事项

1. 本项目为教学实训项目，医疗相关内容仅供参考，不能替代专业医生诊断
2. 生产环境部署请修改默认密码和盐值
3. 建议使用 HTTPS 部署，保护用户数据安全
4. 定期备份 MySQL 数据库

## License

本项目仅用于教学实训目的。
