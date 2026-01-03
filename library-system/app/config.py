# 数据库配置
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:xpl2771019676@localhost:3306/library_system'
SQLALCHEMY_TRACK_MODIFICATIONS = False
DEBUG = True

# JWT配置
from datetime import timedelta
JWT_SECRET_KEY = 'your-secret-key-123456'
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)  # Token有效期7天