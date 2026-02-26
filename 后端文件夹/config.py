"""
个人博客系统配置文件
支持从环境变量读取配置
"""

import os
from pathlib import Path

# ========== 路径配置 ==========

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据库路径
DATABASE_PATH = PROJECT_ROOT / os.getenv("DATABASE_PATH", "数据库初始化/blog_database.db")

# 上传文件目录
UPLOAD_DIR = Path(__file__).parent / os.getenv("UPLOAD_DIR", "uploads")
AVATAR_DIR = Path(__file__).parent / os.getenv("AVATAR_DIR", "uploads/avatars")

# 确保目录存在
AVATAR_DIR.mkdir(parents=True, exist_ok=True)

# ========== 服务器配置 ==========

# 服务器主机和端口
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# 开发环境标志
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# ========== 安全配置 ==========

# JWT 配置
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-please-make-it-long-and-random")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# 密码加密轮数
BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "12"))

# ========== 文件上传配置 ==========

# 头像文件配置
ALLOWED_AVATAR_TYPES = os.getenv("ALLOWED_AVATAR_TYPES", "image/jpeg,image/png,image/gif,image/webp").split(",")
MAX_AVATAR_SIZE = int(os.getenv("MAX_AVATAR_SIZE", "5242880"))  # 默认 5MB
AVATAR_FILENAME_LENGTH = int(os.getenv("AVATAR_FILENAME_LENGTH", "32"))

# ========== 分页配置 ==========

# 默认分页大小
DEFAULT_PAGE_SIZE = int(os.getenv("DEFAULT_PAGE_SIZE", "20"))
MAX_PAGE_SIZE = int(os.getenv("MAX_PAGE_SIZE", "100"))

# ========== 缓存配置 ==========

# 简单的内存缓存时间（秒）
CACHE_EXPIRE_SECONDS = int(os.getenv("CACHE_EXPIRE_SECONDS", "300"))  # 5分钟

# ========== 日志配置 ==========

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# ========== 数据库配置 ==========

# SQLite 配置
SQLITE_TIMEOUT = float(os.getenv("SQLITE_TIMEOUT", "30.0"))
SQLITE_CHECK_SAME_THREAD = os.getenv("SQLITE_CHECK_SAME_THREAD", "false").lower() == "true"

# ========== CORS 配置 ==========

# 允许的源（生产环境请设置具体的域名）
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080,http://127.0.0.1:3000,http://127.0.0.1:8080,*").split(",")

ALLOWED_METHODS = os.getenv("ALLOWED_METHODS", "GET,POST,PUT,DELETE,OPTIONS").split(",")
ALLOWED_HEADERS = os.getenv("ALLOWED_HEADERS", "*").split(",")
ALLOW_CREDENTIALS = os.getenv("ALLOW_CREDENTIALS", "true").lower() == "true"

# ========== 业务规则配置 ==========

# 用户名规则
USERNAME_MIN_LENGTH = int(os.getenv("USERNAME_MIN_LENGTH", "3"))
USERNAME_MAX_LENGTH = int(os.getenv("USERNAME_MAX_LENGTH", "50"))
USERNAME_PATTERN = os.getenv("USERNAME_PATTERN", r"^[a-zA-Z0-9_]+$")

# 密码规则
PASSWORD_MIN_LENGTH = int(os.getenv("PASSWORD_MIN_LENGTH", "6"))
PASSWORD_MAX_LENGTH = int(os.getenv("PASSWORD_MAX_LENGTH", "128"))

# 文章标题长度
ARTICLE_TITLE_MAX_LENGTH = int(os.getenv("ARTICLE_TITLE_MAX_LENGTH", "255"))

# 标签最大数量（每篇文章）
MAX_TAGS_PER_ARTICLE = int(os.getenv("MAX_TAGS_PER_ARTICLE", "10"))

# 搜索关键词最大长度
SEARCH_QUERY_MAX_LENGTH = int(os.getenv("SEARCH_QUERY_MAX_LENGTH", "100"))

# ========== 管理员配置 ==========

# 默认管理员账户（仅用于初始化）
DEFAULT_ADMIN_USERNAME = os.getenv("DEFAULT_ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_EMAIL = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@blog.com")
DEFAULT_ADMIN_PASSWORD = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")

# ========== 性能配置 ==========

# 数据库连接池大小
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))

# 请求超时时间（秒）
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

# ========== 第三方服务配置 ==========

# 邮件服务（预留）
EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
EMAIL_SMTP_SERVER = os.getenv("EMAIL_SMTP_SERVER", "")
EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))
EMAIL_USERNAME = os.getenv("EMAIL_USERNAME", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")

# 文件存储服务（预留）
USE_CLOUD_STORAGE = os.getenv("USE_CLOUD_STORAGE", "false").lower() == "true"
CLOUD_STORAGE_BUCKET = os.getenv("CLOUD_STORAGE_BUCKET", "")
CLOUD_STORAGE_REGION = os.getenv("CLOUD_STORAGE_REGION", "")

# ========== 功能开关 ==========

# 启用用户注册
ALLOW_REGISTRATION = os.getenv("ALLOW_REGISTRATION", "true").lower() == "true"

# 启用文章评论（预留）
ENABLE_COMMENTS = os.getenv("ENABLE_COMMENTS", "false").lower() == "true"

# 启用文章点赞（预留）
ENABLE_LIKES = os.getenv("ENABLE_LIKES", "false").lower() == "true"

# 启用搜索功能
ENABLE_SEARCH = os.getenv("ENABLE_SEARCH", "true").lower() == "true"

# 启用标签功能
ENABLE_TAGS = os.getenv("ENABLE_TAGS", "true").lower() == "true"

# 启用推荐功能
ENABLE_RECOMMENDATIONS = os.getenv("ENABLE_RECOMMENDATIONS", "false").lower() == "true"

# ========== 开发工具配置 ==========

# API 文档配置
API_TITLE = os.getenv("API_TITLE", "个人博客系统 API")
API_DESCRIPTION = os.getenv("API_DESCRIPTION", "基于 FastAPI 和 SQLite 的个人博客系统后端 API")
API_VERSION = os.getenv("API_VERSION", "1.0.0")

# Swagger UI 配置
SWAGGER_UI_PARAMETERS = {
    "displayRequestDuration": True,
    "docExpansion": "none",
    "filter": True,
    "showExtensions": True,
    "showCommonExtensions": True,
    "syntaxHighlight": {
        "activate": True,
        "theme": "arta"
    }
}