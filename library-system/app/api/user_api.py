from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models.user import User

user_api = Blueprint('user_api', __name__, url_prefix='/api/user')

# ===== 注册接口 =====
@user_api.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 0)

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': '用户名已存在'}), 400

    new_user = User(
        username=username,
        role=int(role)
    )
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': '注册成功'
    }), 200

# ===== 登录接口 =====
@user_api.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

    # identity 必须是字符串
    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'success': True,
        'message': '登录成功',
        'data': {
            'token': access_token,
            'user_id': user.id,
            'username': user.username,
            'role': user.role,
            'role_name': '管理员' if user.role == 1 else '普通用户'
        }
    }), 200

# ===== 获取用户信息 =====
@user_api.route('/info', methods=['GET'])
@jwt_required()
def get_user_info():
    user_id_str = get_jwt_identity()
    try:
        user_id = int(user_id_str)
    except ValueError:
        return jsonify({'success': False, 'message': '用户ID格式错误'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': user.id,
            'username': user.username,
            'role': user.role
        }
    }), 200

# ===== 刷新 Token =====
@user_api.route('/refresh', methods=['POST'])
@jwt_required()
def refresh_token():
    user_id_str = get_jwt_identity()
    try:
        user_id = int(user_id_str)
    except ValueError:
        return jsonify({'success': False, 'message': '用户ID格式错误'}), 400

    new_token = create_access_token(identity=str(user_id))

    return jsonify({
        'success': True,
        'data': {
            'token': new_token
        }
    }), 200