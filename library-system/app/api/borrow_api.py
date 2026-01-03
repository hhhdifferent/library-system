from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app import db
from app.models.borrow import BorrowRecord
from app.models.book import Book
from app.models.user import User

import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

borrow_api = Blueprint('borrow_api', __name__, url_prefix='/api/borrow')

# ===== 借书接口 =====
@borrow_api.route('/add', methods=['POST'])
@jwt_required()
def borrow_add():
    try:
        data = request.get_json(force=True)
        logger.debug(f"收到的请求数据: {data}")

        if not data:
            logger.error("请求体为空")
            return jsonify({
                'success': False,
                'message': '请求体不能为空',
                'errors': {'request_body': '未收到任何JSON数据'}
            }), 422

        book_id = data.get('book_id')
        if not book_id:
            logger.error("缺少 book_id 参数")
            return jsonify({
                'success': False,
                'message': '缺少 book_id 参数',
                'errors': {'book_id': 'book_id 不能为空'}
            }), 422

        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            logger.error(f"book_id 格式错误: {book_id}")
            return jsonify({
                'success': False,
                'message': 'book_id 必须是整数',
                'errors': {'book_id': f'book_id 格式错误，应为整数，收到: {book_id}'}
            }), 422

        user_id_str = get_jwt_identity()
        try:
            user_id = int(user_id_str)
        except ValueError:
            logger.error(f"用户ID格式错误: {user_id_str}")
            return jsonify({
                'success': False,
                'message': '用户ID格式错误',
                'errors': {'user_id': f'收到: {user_id_str}'}
            }), 422

        user = User.query.get(user_id)
        if not user:
            logger.error(f"用户不存在，user_id={user_id}")
            return jsonify({
                'success': False,
                'message': '用户不存在',
                'errors': {'user_id': f'用户ID {user_id} 不存在'}
            }), 404

        book = Book.query.get(book_id)
        if not book:
            logger.error(f"图书不存在，book_id={book_id}")
            return jsonify({
                'success': False,
                'message': '图书不存在',
                'errors': {'book_id': f'图书ID {book_id} 不存在'}
            }), 404

        if book.stock <= 0:
            logger.error(f"库存不足，book_id={book_id}, stock={book.stock}")
            return jsonify({
                'success': False,
                'message': '库存不足',
                'errors': {'stock': f'库存不足，当前库存: {book.stock}'}
            }), 400

        new_borrow = BorrowRecord(
            user_id=user_id,
            book_id=book_id,
            borrow_time=datetime.utcnow(),
            due_time=datetime.utcnow() + timedelta(days=14)
        )
        db.session.add(new_borrow)

        book.stock -= 1
        db.session.commit()

        logger.info(f"借书成功，borrow_id={new_borrow.id}, book_id={book_id}, user_id={user_id}")
        return jsonify({
            'success': True,
            'message': '借书成功',
            'data': {
                'borrow_id': new_borrow.id,
                'due_time': new_borrow.due_time.strftime("%Y-%m-%d %H:%M:%S")
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"借书接口异常: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'message': '服务器错误',
            'errors': {'server_error': str(e)}
        }), 500

# ===== 借阅列表接口 =====
@borrow_api.route('/list', methods=['GET'])
@jwt_required()
def borrow_list():
    try:
        page = request.args.get('page', 1, type=int)
        size = request.args.get('size', 10, type=int)

        user_id_str = get_jwt_identity()
        try:
            user_id = int(user_id_str)
        except ValueError:
            logger.error(f"用户ID格式错误: {user_id_str}")
            return jsonify({
                'success': False,
                'message': '用户ID格式错误'
            }), 400

        user = User.query.get(user_id)
        if not user:
            logger.error(f"用户不存在: {user_id}")
            return jsonify({
                'success': False,
                'message': '用户不存在'
            }), 404

        # 普通用户只能看自己的记录，管理员可以看所有
        query = BorrowRecord.query
        if user.role != 1:
            query = query.filter_by(user_id=user_id)

        pagination = query.order_by(BorrowRecord.borrow_time.desc()).paginate(page=page, per_page=size)
        records = pagination.items

        result = []
        for br in records:
            book = Book.query.get(br.book_id)
            result.append({
                'id': br.id,
                'user_id': br.user_id,
                'book_id': br.book_id,
                'book_title': book.title if book else '未知图书',
                'borrow_time': br.borrow_time.strftime("%Y-%m-%d %H:%M:%S"),
                'due_time': br.due_time.strftime("%Y-%m-%d %H:%M:%S"),
                'return_time': br.return_time.strftime("%Y-%m-%d %H:%M:%S") if br.return_time else None,
                'status': 1 if not br.return_time else 0,
                'status_text': '未归还' if not br.return_time else '已归还'
            })

        return jsonify({
            'success': True,
            'data': result,
            'pagination': {
                'total': pagination.total,
                'pages': pagination.pages,
                'page': page,
                'size': size
            }
        }), 200

    except Exception as e:
        logger.error(f"借阅列表接口异常: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'message': '服务器错误'
        }), 500

# ===== 归还图书接口 =====
@borrow_api.route('/return/<int:borrow_id>', methods=['POST'])
@jwt_required()
def return_book(borrow_id):
    try:
        borrow = BorrowRecord.query.get(borrow_id)
        if not borrow:
            return jsonify({'success': False, 'message': '借阅记录不存在'}), 404

        # 已归还则直接返回
        if borrow.return_time:
            return jsonify({'success': False, 'message': '图书已归还'}), 400

        # 标记归还时间
        borrow.return_time = datetime.utcnow()
        db.session.commit()

        # 库存加1
        book = Book.query.get(borrow.book_id)
        if book:
            book.stock += 1
            db.session.commit()

        return jsonify({'success': True, 'message': '归还成功'}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"归还图书接口异常: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': '服务器错误'}), 500

# ===== 续借功能 =====
@borrow_api.route('/renew/<int:borrow_id>', methods=['POST'])
@jwt_required()
def renew_borrow(borrow_id):
    try:
        borrow = BorrowRecord.query.get(borrow_id)
        if not borrow:
            logger.error(f"续借失败：借阅记录不存在，borrow_id={borrow_id}")
            return jsonify({'success': False, 'message': '借阅记录不存在'}), 404

        if borrow.return_time:
            logger.error(f"续借失败：图书已归还，borrow_id={borrow_id}")
            return jsonify({'success': False, 'message': '图书已归还，无法续借'}), 400

        if borrow.is_overdue():
            logger.error(f"续借失败：记录已逾期，borrow_id={borrow_id}")
            return jsonify({'success': False, 'message': '逾期记录不能续借'}), 400

        # 续借延长 30 天
        borrow.due_time += timedelta(days=30)
        db.session.commit()

        logger.info(f"续借成功，borrow_id={borrow_id}，新到期时间={borrow.due_time}")
        return jsonify({
            'success': True,
            'message': '续借成功，到期时间延长30天',
            'data': {'new_due_time': borrow.due_time.strftime("%Y-%m-%d %H:%M:%S")}
        }), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"续借接口异常: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': '服务器错误'}), 500

# ===== 逾期检测功能（管理员） =====
@borrow_api.route('/check_overdue', methods=['POST'])
@jwt_required()
def check_overdue():
    try:
        user_id_str = get_jwt_identity()
        user_id = int(user_id_str)
        user = User.query.get(user_id)

        if not user or user.role != 1:
            return jsonify({'success': False, 'message': '无权限执行此操作'}), 403

        now = datetime.utcnow()
        # 查询所有未归还且到期时间早于当前时间的记录
        overdue_records = BorrowRecord.query.filter(
            BorrowRecord.return_time == None,
            BorrowRecord.due_time < now
        ).all()

        for br in overdue_records:
            br.status = 2  # 标记为逾期
        db.session.commit()

        logger.info(f"逾期检测完成，共更新 {len(overdue_records)} 条记录")
        return jsonify({
            'success': True,
            'message': f'逾期检测完成，共更新 {len(overdue_records)} 条记录'
        }), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"逾期检测接口异常: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': '服务器错误'}), 500