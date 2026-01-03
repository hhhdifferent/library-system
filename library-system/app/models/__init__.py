# 把拆分的模型导入，让db能识别创建表
from .user import User
from .book import Book
from .borrow import BorrowRecord

__all__ = ['User', 'Book', 'BorrowRecord']