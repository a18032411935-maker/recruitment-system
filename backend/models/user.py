"""
用户画像模型
"""
from datetime import datetime
from models import db


class UserProfile(db.Model):
    __tablename__ = 'user_profiles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    expected_city = db.Column(db.String(50), default='')
    expected_industry = db.Column(db.String(100), default='')
    experience = db.Column(db.String(50), default='')
    education = db.Column(db.String(50), default='')
    skills = db.Column(db.Text, default='[]')  # JSON数组
    expected_salary_min = db.Column(db.Integer, default=0)
    expected_salary_max = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'expected_city': self.expected_city,
            'expected_industry': self.expected_industry,
            'experience': self.experience,
            'education': self.education,
            'skills': json.loads(self.skills) if self.skills else [],
            'expected_salary_min': self.expected_salary_min,
            'expected_salary_max': self.expected_salary_max,
        }
