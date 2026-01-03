from flask import Blueprint, request, jsonify
from app import db
from app.models.book import Book

book_api = Blueprint('book_api', __name__, url_prefix='/api/book')


# 入库
@book_api.route('/add', methods=['POST'])
def add_book():
    try:
        data = request.get_json()
        if not data.get('isbn'):
            return jsonify({'success': False, 'message': 'ISBN不能为空'})
        if Book.query.filter_by(isbn=data['isbn']).first():
            return jsonify({'success': False, 'message': '该ISBN图书已存在'})
        new_book = Book(
            isbn=data['isbn'],
            title=data['title'],
            author=data.get('author', ''),
            publisher=data.get('publisher', ''),
            location=data.get('location', ''),
            stock=data.get('stock', 1)
        )
        db.session.add(new_book)
        db.session.commit()
        return jsonify({'success': True, 'message': '图书入库成功！'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'入库失败：{str(e)}'})


# 多字段组合查询+分页
@book_api.route('/list', methods=['GET'])
def list_books():
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))  # 页码，默认第1页
        size = int(request.args.get('size', 10))  # 每页条数，默认10条
        isbn = request.args.get('isbn', '')
        title = request.args.get('title', '')
        author = request.args.get('author', '')
        publisher = request.args.get('publisher', '')

        # 构建查询条件
        query = Book.query
        if isbn:
            query = query.filter(Book.isbn.like(f'%{isbn}%'))
        if title:
            query = query.filter(Book.title.like(f'%{title}%'))
        if author:
            query = query.filter(Book.author.like(f'%{author}%'))
        if publisher:
            query = query.filter(Book.publisher.like(f'%{publisher}%'))

        # 分页查询
        paginated_books = query.paginate(page=page, per_page=size, error_out=False)

        # 格式化数据
        book_list = [{
            'id': book.id,
            'isbn': book.isbn,
            'title': book.title,
            'author': book.author,
            'publisher': book.publisher,
            'location': book.location,
            'stock': book.stock
        } for book in paginated_books.items]

        return jsonify({
            'success': True,
            'data': book_list,
            'pagination': {
                'total': paginated_books.total,  # 总条数
                'pages': paginated_books.pages,  # 总页数
                'page': page,  # 当前页
                'size': size  # 每页条数
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取失败：{str(e)}', 'data': [], 'pagination': {}})


# 单本图书详情
@book_api.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    try:
        book = Book.query.get(book_id)
        if not book:
            return jsonify({'success': False, 'message': '图书不存在'})
        return jsonify({
            'success': True,
            'data': {
                'id': book.id,
                'isbn': book.isbn,
                'title': book.title,
                'author': book.author,
                'publisher': book.publisher,
                'location': book.location,
                'stock': book.stock
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})