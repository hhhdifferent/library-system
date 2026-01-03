# 导入拆分的api蓝图（确保是实例，不是模块）
from .user_api import user_api
from .book_api import book_api
from .borrow_api import borrow_api
from .stat_api import stat_api

# 统一导出
__all__ = ['user_api', 'book_api', 'borrow_api', 'stat_api']