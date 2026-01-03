from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates'))
    app.config.from_pyfile('config.py')
    app.config['JSON_AS_ASCII'] = False  # 关键配置
    # 打印当前加载的配置
    print("🔑 当前加载的 JWT_SECRET_KEY:", app.config.get("JWT_SECRET_KEY"))
    print("⏰ 当前加载的 JWT_ACCESS_TOKEN_EXPIRES:", app.config.get("JWT_ACCESS_TOKEN_EXPIRES"))

    db.init_app(app)
    jwt.init_app(app)

    return app