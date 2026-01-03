from flask import render_template
from app import create_app, db

# 导入蓝图
from app.api import user_api, book_api, borrow_api, stat_api

app = create_app()

# 注册蓝图
app.register_blueprint(user_api)
app.register_blueprint(book_api)
app.register_blueprint(borrow_api)
app.register_blueprint(stat_api)

# 主页路由
@app.route('/')
def index():
    return render_template('index.html')  # 确保 index.html 在 templates 目录下

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ 数据库表创建成功！")
    app.run(debug=True, host='127.0.0.1', port=5000)