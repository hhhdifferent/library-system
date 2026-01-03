from app import db

class Book(db.Model):
    __tablename__ = 'book'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100))
    publisher = db.Column(db.String(100))
    location = db.Column(db.String(100))
    stock = db.Column(db.Integer, default=1)  # 库存

    def __repr__(self):
        return f'<Book {self.title}>'