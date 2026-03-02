"""数据库配置"""
import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

# 加载 backend/.env（不设置则仍用环境变量或默认值）
load_dotenv(Path(__file__).resolve().parent / ".env")

# MySQL 连接配置，可从环境变量或 .env 读取
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "auto_test_platform")

# 密码中的特殊字符需要编码
_password = quote_plus(MYSQL_PASSWORD) if MYSQL_PASSWORD else ""
DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{_password}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
)

# Redis（Celery 队列与结果）
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")
REDIS_URL = (
    f"redis://:{quote_plus(REDIS_PASSWORD)}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    if REDIS_PASSWORD
    else f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
)
