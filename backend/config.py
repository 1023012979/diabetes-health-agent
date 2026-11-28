"""
配置管理模块
通过环境变量或 .env 文件配置应用
"""
import os

# 加载项目根目录 / backend 目录下的 .env 文件（若存在）
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))


class Config:
    """应用配置"""

    # ===== 应用配置 =====
    APP_NAME = "糖尿病预治智能助手"
    APP_VERSION = "1.0.0"
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))

    # ===== 数据库配置（MySQL） =====
    MYSQL_HOST = os.environ.get('MYSQL_HOST', '127.0.0.1')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'diabetes_assistant')
    DB_PATH = f"mysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

    # ===== LLM 配置 =====
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'mock')  # ollama / deepseek / dify / mock

    # Ollama 配置
    OLLAMA_API_BASE = os.environ.get('OLLAMA_API_BASE', 'http://localhost:11434/v1')
    OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'qwen2.5:7b')

    # DeepSeek 配置
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    DEEPSEEK_API_BASE = os.environ.get('DEEPSEEK_API_BASE', 'https://api.deepseek.com/v1')
    DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')

    # Dify 配置
    DIFY_API_KEY = os.environ.get('DIFY_API_KEY', '')
    DIFY_API_BASE = os.environ.get('DIFY_API_BASE', 'http://localhost/v1')
    DIFY_USER_ID = os.environ.get('DIFY_USER_ID', 'diabetes-assistant-user')

    # ===== 安全配置 =====
    # 密码加密盐值，生产环境请修改为随机字符串
    PASSWORD_SALT = os.environ.get('PASSWORD_SALT', 'diabetes_assistant_salt_2024')

    # ===== 分页配置 =====
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    @classmethod
    def as_dict(cls):
        return {
            'APP_NAME': cls.APP_NAME,
            'APP_VERSION': cls.APP_VERSION,
            'DEBUG': cls.DEBUG,
            'HOST': cls.HOST,
            'PORT': cls.PORT,
            'LLM_PROVIDER': cls.LLM_PROVIDER,
        }
