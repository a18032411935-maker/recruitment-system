"""
数据库模型初始化
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_db(app):
    """初始化数据库"""
    db.init_app(app)
    with app.app_context():
        # 导入所有模型
        from models.job import Job              # noqa: F401
        from models.skill import Skill          # noqa: F401
        from models.user import UserProfile     # noqa: F401
        from models.chat import ChatHistory     # noqa: F401
        db.create_all()
