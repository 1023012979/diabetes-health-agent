# 糖尿病预治智能助手 - Flask 后端

基于 Python Flask + SQLite + DeepSeek API 的后端服务。

## 技术栈

- **Web框架**: Flask 3.0
- **数据库**: SQLite（Python自带，无需额外安装）
- **AI模型**: DeepSeek API（可选，不配置则使用本地模拟）
- **跨域**: flask-cors

## 快速开始

### 方式一：一键启动（推荐）

双击项目根目录下的 `启动后端.bat`，自动安装依赖并启动服务。

### 方式二：手动启动

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install flask flask-cors requests

# 启动服务
python app.py
```

启动成功后访问：http://localhost:5000/api/health

## 配置 DeepSeek API（可选）

如果需要使用真实的 DeepSeek 大模型，设置环境变量：

```bash
# Windows
set DEEPSEEK_API_KEY=sk-你的APIKey

# 然后启动
python app.py
```

或者直接在 `deepseek_client.py` 中修改：
```python
DEEPSEEK_API_KEY = 'sk-你的APIKey'
```

不配置也能运行，AI功能会使用本地模拟回复。

## API 接口列表

### 首页数据
- `GET /api/home` - 获取首页轮播图、医生、文章、糖尿病类型
- `GET /api/article/<id>` - 获取文章详情
- `GET /api/diabetes-type/<id>` - 获取糖尿病类型详情

### 用户认证
- `POST /api/auth/register` - 注册
- `POST /api/auth/login` - 登录

### 健康档案
- `GET /api/profile/<username>` - 获取健康档案
- `POST /api/profile/<username>` - 保存健康档案

### 风险评估
- `POST /api/assess` - 糖尿病风险评估（基于中国糖尿病风险评分表）

### 方案生成
- `POST /api/plan` - 生成个性化饮食运动方案
- `GET /api/plan/<username>` - 获取最新方案

### 打卡
- `POST /api/checkin` - 打卡
- `POST /api/checkin/cancel` - 取消打卡
- `GET /api/checkin/<username>/<date>` - 获取某日打卡列表
- `GET /api/checkin/stats/<username>` - 获取打卡统计
- `GET /api/checkin/history/<username>?days=7` - 获取打卡历史

### AI对话
- `POST /api/chat` - 发送消息（AI助手/医师咨询）
- `GET /api/chat/history/<username>?type=ai` - 获取对话历史
- `POST /api/chat/clear` - 清空对话记录

### 健康检查
- `GET /api/health` - 服务健康检查

## 数据库

数据库文件：`backend/diabetes.db`（首次启动自动创建）

包含表：
- users - 用户表
- health_profiles - 健康档案表
- checkins - 打卡记录表
- chat_records - 对话记录表
- plans - 方案表

## 演示账号

- 普通用户：`user` / `user123`
- 管理员：`admin` / `admin123`

## 前端对接

前端配置文件 `js/config.js` 中设置：
```javascript
const CONFIG = {
    mode: 'backend',  // 切换到后端模式
    backendBase: 'http://localhost:5000/api'
};
```
