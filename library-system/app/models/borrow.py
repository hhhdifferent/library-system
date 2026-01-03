from app import db
from datetime import datetime


class BorrowRecord(db.Model):
    __tablename__ = 'borrow_record'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    borrow_time = db.Column(db.DateTime, default=datetime.utcnow)
    due_time = db.Column(db.DateTime)
    return_time = db.Column(db.DateTime, nullable=True)  # 实际归还时间
    status = db.Column(db.Integer, default=1)  # 1=借阅中，0=已归还，2=逾期

    # 检查是否逾期
    def is_overdue(self):
        if self.status != 1:
            return False
        return datetime.utcnow() > self.due_time

    def __repr__(self):
        return f'<BorrowRecord {self.id}>'