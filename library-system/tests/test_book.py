import pytest
from app import create_app, db
from app.models.book import Book

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

def test_add_book(app):
    with app.app_context():
        book = Book(isbn='9787111641247', title='Python编程', author='张三', publisher='机械工业', location='A1', stock=10)
        db.session.add(book)
        db.session.commit()
        assert Book.query.count() == 1