from app import db
import hashlib
from datetime import datetime

class User(db.Model):
    """用户模型（包含密码加密/校验、角色区分）"""
    __tablename__ = 'user'

    # 核心字段
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False, comment='用户名（唯一）')
    password = db.Column(db.String(32), nullable=False, comment='MD5加密后的密码')
    role = db.Column(db.Integer, default=0, comment='角色：0=普通用户，1=管理员')
    create_time = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')

    def __repr__(self):
        return f'<User {self.username} (role: {self.role})>'

    @staticmethod
    def encrypt_password(password):
        """
        密码加密（MD5）
        :param password: 明文密码
        :return: 加密后的32位字符串
        """
        if not isinstance(password, str):
            password = str(password)
        salt = "library_system_2025"
        return hashlib.md5((password + salt).encode('utf-8')).hexdigest()

    def set_password(self, password):
        """
        设置密码（加密）
        """
        self.password = self.encrypt_password(password)

    def check_password(self, password):
        """
        校验密码
        :param password: 明文密码
        :return: True=密码正确，False=密码错误
        """
        if not self.password:
            return False
        return self.password == self.encrypt_password(password)

    def to_dict(self):
        """模型转字典（用于接口返回）"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'role_name': '管理员' if self.role == 1 else '普通用户',
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S')
        }