# 部署指南

本文档介绍如何将糖尿病预治智能助手部署到生产环境。

## 环境要求

- Python 3.11+
- Node.js 16+（可选，用于前端构建）
- Docker & Docker Compose（推荐）
- 或 Nginx + Gunicorn 手动部署

## 方式一：Docker Compose 部署（推荐）

### 1. 克隆代码
```bash
git clone <your-repo-url>
cd diabetes-assistant
```

### 2. 配置环境变量
```bash
cp .env.example .env
```

编辑 `.env` 文件，修改以下配置：
```bash
# 生产环境必须修改
PASSWORD_SALT=your_random_secret_here
LLM_PROVIDER=deepseek  # 或 ollama / mock
DEEPSEEK_API_KEY=your_api_key  # 如果使用 DeepSeek
```

### 3. 启动服务
```bash
# 构建并启动
docker-compose up -d --build

# 查看日志
docker-compose logs -f
```

### 4. 验证部署
- 前端访问：http://your-server-ip:8080
- 后端健康检查：http://your-server-ip:5000/api/health

## 方式二：手动部署

### 1. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量
```bash
export LLM_PROVIDER=deepseek
export DEEPSEEK_API_KEY=your_api_key
export PASSWORD_SALT=your_random_secret
```

### 3. 启动后端服务
```bash
# 生产环境使用 Gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 app:app
```

### 4. 配置 Nginx
将项目根目录的静态文件部署到 Nginx，并配置 API 反向代理：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/diabetes-assistant;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 数据库迁移

SQLite 数据库文件位于 `backend/diabetes.db`。首次启动会自动创建表结构。

如需备份数据库：
```bash
cp backend/diabetes.db backup/diabetes_$(date +%Y%m%d).db
```

## 配置 HTTPS

推荐使用 Let's Encrypt 免费证书：

```bash
# 安装 certbot
sudo apt install certbot python3-certbot-nginx

# 申请证书
sudo certbot --nginx -d your-domain.com
```

## 常见问题

### 1. 端口被占用
修改 `.env` 文件中的 `PORT` 配置，或修改 `docker-compose.yml` 中的端口映射。

### 2. LLM 调用失败
- 检查 `LLM_PROVIDER` 配置是否正确
- 如果使用 Ollama，确保 Ollama 服务已启动
- 如果使用 DeepSeek，检查 API Key 是否正确

### 3. 跨域问题
后端已配置 CORS，允许所有来源访问。生产环境建议限制为具体域名。

### 4. 数据库锁
SQLite 适合小流量应用。如果并发量大，建议迁移到 MySQL 或 PostgreSQL。

## 性能优化建议

1. 启用 Gunicorn 多 worker 进程
2. 配置 Nginx 静态资源缓存
3. 启用 gzip 压缩
4. 数据库定期备份
5. 监控服务健康状态
