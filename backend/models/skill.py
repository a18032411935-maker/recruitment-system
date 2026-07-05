"""
技能数据模型
"""
from models import db


class Skill(db.Model):
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True, index=True)
    category = db.Column(db.String(50), default='其他', index=True)
    frequency = db.Column(db.Integer, default=0)
    avg_salary = db.Column(db.Float, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'frequency': self.frequency,
            'avg_salary': round(self.avg_salary, 1)
        }
