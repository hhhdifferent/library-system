from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from sqlalchemy import or_
from app import db
from app.models.borrow import BorrowRecord
from app.models.book import Book
from app.models.user import User

stat_api = Blueprint('stat_api', __name__, url_prefix='/api/stat')

@stat_api.route('/book/rank', methods=['GET'])
@jwt_required()
def book_rank():
    user_id_str = get_jwt_identity()
    try:
        user_id = int(user_id_str)
    except ValueError:
        return jsonify({'success': False, 'message': '用户ID格式错误'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    if user.role != 1:
        return jsonify({'success': False, 'message': '无权限查看统计报表'}), 403

    period = request.args.get('period', 'month').strip().lower()
    now = datetime.utcnow()

    if period == 'month':
        start_time = now - timedelta(days=30)
    elif period == 'quarter':
        start_time = now - timedelta(days=90)
    else:
        return jsonify({'success': False, 'message': 'period只能是month/quarter'}), 400

    rank_data = db.session.query(
        Book.id,
        Book.title,
        db.func.count(BorrowRecord.id).label('borrow_count')
    ).outerjoin(
        BorrowRecord,
        (Book.id == BorrowRecord.book_id) & (BorrowRecord.borrow_time.isnot(None))
    ).filter(
        or_(
            BorrowRecord.borrow_time.is_(None),
            BorrowRecord.borrow_time >= start_time
        )
    ).group_by(
        Book.id, Book.title
    ).order_by(
        db.desc('borrow_count')
    ).limit(10).all()

    result = []
    for item in rank_data:
        book_id, book_title, borrow_count = item
        result.append({
            'book_id': book_id,
            'book_title': book_title,
            'borrow_count': borrow_count
        })

    return jsonify({
        'success': True,
        'data': result
    }), 200

@stat_api.route('/user/rank', methods=['GET'])
@jwt_required()
def user_rank():
    user_id_str = get_jwt_identity()
    try:
        user_id = int(user_id_str)
    except ValueError:
        return jsonify({'success': False, 'message': '用户ID格式错误'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    if user.role != 1:
        return jsonify({'success': False, 'message': '无权限查看统计报表'}), 403

    period = request.args.get('period', 'month').strip().lower()
    now = datetime.utcnow()

    if period == 'month':
        start_time = now - timedelta(days=30)
    elif period == 'quarter':
        start_time = now - timedelta(days=90)
    else:
        return jsonify({'success': False, 'message': 'period只能是month/quarter'}), 400

    rank_data = db.session.query(
        User.id,
        User.username,
        db.func.count(BorrowRecord.id).label('borrow_count')
    ).outerjoin(
        BorrowRecord,
        (User.id == BorrowRecord.user_id) & (BorrowRecord.borrow_time.isnot(None))
    ).filter(
        or_(
            BorrowRecord.borrow_time.is_(None),
            BorrowRecord.borrow_time >= start_time
        )
    ).group_by(
        User.id, User.username
    ).order_by(
        db.desc('borrow_count')
    ).limit(10).all()

    result = []
    for item in rank_data:
        user_id, username, borrow_count = item
        result.append({
            'user_id': user_id,
            'username': username,
            'borrow_count': borrow_count
        })

    return jsonify({
        'success': True,
        'data': result
    }), 200