"""
聊天记录模型
"""
from datetime import datetime
from models import db


class ChatHistory(db.Model):
    __tablename__ = 'chat_history'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    session_id = db.Column(db.String(64), nullable=False, index=True)
    role = db.Column(db.String(16), nullable=False)          # 'user' | 'assistant'
    content = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(32), default='local')       # 'deepseek' | 'local'
    # RAG 检索元数据
    total_hits = db.Column(db.Integer, default=0)            # 数据库命中条数
    db_total = db.Column(db.Integer, default=0)              # 当时数据库总条数
    search_time_ms = db.Column(db.Integer, default=0)        # 检索耗时
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'role': self.role,
            'content': self.content[:500],
            'source': self.source,
            'total_hits': self.total_hits,
            'search_time_ms': self.search_time_ms,
            'created_at': str(self.created_at),
        }
