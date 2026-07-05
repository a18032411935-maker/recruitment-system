"""
岗位数据模型
"""
from datetime import datetime
from models import db


# 岗位-技能关联表
job_skills = db.Table(
    'job_skills',
    db.Column('job_id', db.Integer, db.ForeignKey('jobs.id'), primary_key=True),
    db.Column('skill_id', db.Integer, db.ForeignKey('skills.id'), primary_key=True)
)


class Job(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    company = db.Column(db.String(200), nullable=False, index=True)
    city = db.Column(db.String(50), nullable=False, index=True)
    district = db.Column(db.String(100), default='')
    salary_min = db.Column(db.Integer, default=0)   # 最低月薪(K)
    salary_max = db.Column(db.Integer, default=0)   # 最高月薪(K)
    salary_avg = db.Column(db.Float, default=0)     # 平均月薪(K)
    experience = db.Column(db.String(50), default='不限')
    education = db.Column(db.String(50), default='不限')
    description = db.Column(db.Text, default='')
    requirements = db.Column(db.Text, default='')
    industry = db.Column(db.String(100), default='', index=True)
    job_type = db.Column(db.String(50), default='全职')
    source = db.Column(db.String(50), default='')
    source_url = db.Column(db.String(500), default='')
    publish_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联技能
    skills = db.relationship(
        'Skill',
        secondary=job_skills,
        lazy='dynamic',
        backref=db.backref('jobs', lazy='dynamic')
    )

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'city': self.city,
            'district': self.district,
            'salary_min': self.salary_min,
            'salary_max': self.salary_max,
            'salary_avg': self.salary_avg,
            'experience': self.experience,
            'education': self.education,
            'description': self.description[:500],
            'requirements': self.requirements[:500],
            'industry': self.industry,
            'job_type': self.job_type,
            'source': self.source,
            'publish_date': str(self.publish_date) if self.publish_date else '',
            'skills': [s.name for s in self.skills.all()]
        }

    def to_detail_dict(self):
        data = self.to_dict()
        data['description'] = self.description
        data['requirements'] = self.requirements
        data['source_url'] = self.source_url
        data['created_at'] = str(self.created_at)
        return data
