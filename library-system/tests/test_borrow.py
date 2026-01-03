import pytest
from app import create_app, db
from app.models.book import Book
from app.models.user import User
from app.api.borrow_api import BorrowBook

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

def test_borrow_stock_zero(app):
    with app.app_context():
        user = User(username='test', password='123')
        book = Book(isbn='9787111641247', title='Python编程', author='张三', publisher='机械工业', location='A1', stock=0)
        db.session.add(user)
        db.session.add(book)
        db.session.commit()
        payload = {'user_id': user.id, 'book_id': book.id}
        result = BorrowBook().post(payload)
        assert result[0]['success'] is False