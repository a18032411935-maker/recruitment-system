"""
数据分析服务
"""
import statistics
from collections import Counter, defaultdict
from models import db
from models.job import Job
from models.skill import Skill
from sqlalchemy import func


class AnalysisService:
    """招聘数据分析服务"""

    @staticmethod
    def get_stats_overview():
        """获取数据概览统计"""
        total_jobs = Job.query.count()
        total_companies = db.session.query(func.count(func.distinct(Job.company))).scalar()
        total_cities = db.session.query(func.count(func.distinct(Job.city))).scalar()
        total_skills = Skill.query.count()

        # 平均薪资
        avg_salary = db.session.query(func.avg(Job.salary_avg)).scalar() or 0

        # 今日新增
        from datetime import date
        today_new = Job.query.filter(Job.created_at >= date.today()).count()

        return {
            'total_jobs': total_jobs,
            'total_companies': total_companies,
            'total_cities': total_cities,
            'total_skills': total_skills,
            'avg_salary': round(float(avg_salary), 1),
            'today_new': today_new,
        }

    @staticmethod
    def get_salary_distribution(city=None, industry=None, experience=None):
        """获取薪资分布数据"""
        query = Job.query

        if city:
            query = query.filter(Job.city == city)
        if industry:
            query = query.filter(Job.industry == industry)
        if experience:
            query = query.filter(Job.experience == experience)

        jobs = query.all()

        # 薪资区间分布
        salary_ranges = [
            {'range': '5K以下', 'min': 0, 'max': 5, 'count': 0},
            {'range': '5-10K', 'min': 5, 'max': 10, 'count': 0},
            {'range': '10-15K', 'min': 10, 'max': 15, 'count': 0},
            {'range': '15-20K', 'min': 15, 'max': 20, 'count': 0},
            {'range': '20-30K', 'min': 20, 'max': 30, 'count': 0},
            {'range': '30-50K', 'min': 30, 'max': 50, 'count': 0},
            {'range': '50K以上', 'min': 50, 'max': 999, 'count': 0},
        ]

        for job in jobs:
            avg = job.salary_avg or (job.salary_min + job.salary_max) / 2
            for sr in salary_ranges:
                if sr['min'] <= avg < sr['max']:
                    sr['count'] += 1
                    break

        # 各城市平均薪资
        city_salary = []
        city_stats = db.session.query(
            Job.city,
            func.count(Job.id),
            func.avg(Job.salary_avg)
        ).group_by(Job.city).order_by(func.avg(Job.salary_avg).desc()).limit(15).all()

        for city_name, count, avg_sal in city_stats:
            city_salary.append({
                'city': city_name,
                'count': count,
                'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
            })

        # 各行业平均薪资
        industry_salary = []
        industry_stats = db.session.query(
            Job.industry,
            func.count(Job.id),
            func.avg(Job.salary_avg)
        ).group_by(Job.industry).order_by(func.avg(Job.salary_avg).desc()).all()

        for ind_name, count, avg_sal in industry_stats:
            industry_salary.append({
                'industry': ind_name,
                'count': count,
                'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
            })

        return {
            'salary_ranges': salary_ranges,
            'city_salary': city_salary,
            'industry_salary': industry_salary,
        }

    @staticmethod
    def get_regional_heat():
        """获取地区就业热度"""
        city_stats = db.session.query(
            Job.city,
            func.count(Job.id).label('count'),
            func.avg(Job.salary_avg).label('avg_salary'),
            func.count(func.distinct(Job.company)).label('companies'),
        ).group_by(Job.city).order_by(func.count(Job.id).desc()).all()

        results = []
        for city_name, count, avg_sal, companies in city_stats:
            results.append({
                'city': city_name,
                'job_count': count,
                'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
                'company_count': companies,
            })

        return results

    @staticmethod
    def get_industry_demand():
        """获取行业需求趋势"""
        # 行业-岗位数
        industry_stats = db.session.query(
            Job.industry,
            func.count(Job.id)
        ).group_by(Job.industry).order_by(func.count(Job.id).desc()).all()

        # 行业-经验分布
        industry_exp = defaultdict(lambda: defaultdict(int))
        jobs = Job.query.all()
        for job in jobs:
            industry_exp[job.industry][job.experience] += 1

        # 热门岗位 Top 20
        hot_jobs = db.session.query(
            Job.title,
            func.count(Job.id).label('count'),
            func.avg(Job.salary_avg).label('avg_sal')
        ).group_by(Job.title).order_by(func.count(Job.id).desc()).limit(20).all()

        return {
            'industries': [{'name': name, 'count': cnt} for name, cnt in industry_stats],
            'hot_jobs': [{
                'title': t, 'count': c,
                'avg_salary': round(float(s), 1) if s else 0
            } for t, c, s in hot_jobs],
        }

    @staticmethod
    def get_requirement_analysis():
        """获取岗位需求分析"""
        # 学历分布
        edu_stats = db.session.query(
            Job.education,
            func.count(Job.id)
        ).group_by(Job.education).order_by(func.count(Job.id).desc()).all()

        # 经验分布
        exp_stats = db.session.query(
            Job.experience,
            func.count(Job.id)
        ).group_by(Job.experience).order_by(func.count(Job.id).desc()).all()

        # 学历-薪资关系
        edu_salary = db.session.query(
            Job.education,
            func.avg(Job.salary_avg)
        ).group_by(Job.education).all()

        # 经验-薪资关系
        exp_salary = db.session.query(
            Job.experience,
            func.avg(Job.salary_avg)
        ).group_by(Job.experience).all()

        return {
            'education_distribution': [
                {'name': e, 'count': c} for e, c in edu_stats
            ],
            'experience_distribution': [
                {'name': e, 'count': c} for e, c in exp_stats
            ],
            'education_salary': [
                {'name': e, 'avg_salary': round(float(s), 1) if s else 0}
                for e, s in edu_salary
            ],
            'experience_salary': [
                {'name': e, 'avg_salary': round(float(s), 1) if s else 0}
                for e, s in exp_salary
            ],
        }

    @staticmethod
    def get_skill_keywords(top=50):
        """获取技能关键词统计"""
        skills = Skill.query.order_by(Skill.frequency.desc()).limit(top).all()

        # 按分类统计
        category_stats = db.session.query(
            Skill.category,
            func.count(Skill.id),
            func.sum(Skill.frequency)
        ).group_by(Skill.category).all()

        return {
            'top_skills': [s.to_dict() for s in skills],
            'categories': [{
                'category': cat,
                'skill_count': cnt,
                'total_frequency': freq or 0
            } for cat, cnt, freq in category_stats],
        }

    @staticmethod
    def get_dashboard_data():
        """获取仪表盘综合数据"""
        # 1. 基础统计
        total_jobs = Job.query.count()
        total_companies = db.session.query(
            func.count(func.distinct(Job.company))
        ).scalar() or 0
        total_cities = db.session.query(
            func.count(func.distinct(Job.city))
        ).scalar() or 0
        avg_salary = round(float(
            db.session.query(func.avg(Job.salary_avg)).scalar() or 0
        ), 1)

        # 2. 全国岗位热度排行 Top 20
        job_ranking = db.session.query(
            Job.title,
            func.count(Job.id).label('cnt'),
            func.avg(Job.salary_avg).label('avg_sal')
        ).group_by(Job.title).order_by(func.count(Job.id).desc()).limit(20).all()

        # 3. 城市就业热度 Top 20
        city_employment = db.session.query(
            Job.city,
            func.count(Job.id).label('cnt'),
            func.avg(Job.salary_avg).label('avg_sal'),
            func.count(func.distinct(Job.company)).label('companies')
        ).group_by(Job.city).order_by(func.count(Job.id).desc()).limit(20).all()

        # 4. 学历需求分布
        edu_dist = db.session.query(
            Job.education, func.count(Job.id)
        ).group_by(Job.education).order_by(func.count(Job.id).desc()).all()
        total_with_edu = sum(c for _, c in edu_dist if c)

        # 5. 经验需求分布
        exp_dist = db.session.query(
            Job.experience, func.count(Job.id)
        ).group_by(Job.experience).order_by(func.count(Job.id).desc()).all()

        # 6. 薪资区间分布
        salary_ranges = [
            {'range': '5K以下', 'min': 0, 'max': 5, 'count': 0},
            {'range': '5-10K', 'min': 5, 'max': 10, 'count': 0},
            {'range': '10-15K', 'min': 10, 'max': 15, 'count': 0},
            {'range': '15-20K', 'min': 15, 'max': 20, 'count': 0},
            {'range': '20-30K', 'min': 20, 'max': 30, 'count': 0},
            {'range': '30-50K', 'min': 30, 'max': 50, 'count': 0},
            {'range': '50K以上', 'min': 50, 'max': 999, 'count': 0},
        ]

        # 7. 薪资箱线图数据：Top 8 城市 × Top 8 岗位
        top_titles = [t for t, _, _ in job_ranking[:8]]
        top_cities = [c for c, _, _, _ in city_employment[:8]]

        salary_breakdown = []
        for city in top_cities:
            for title in top_titles:
                jobs = Job.query.filter(
                    Job.city == city,
                    Job.title == title,
                    Job.salary_avg > 0
                ).all()
                if len(jobs) >= 3:
                    salaries = sorted([j.salary_avg for j in jobs])
                    q1_idx = len(salaries) // 4
                    median_idx = len(salaries) // 2
                    q3_idx = 3 * len(salaries) // 4
                    salary_breakdown.append({
                        'city': city,
                        'title': title,
                        'count': len(salaries),
                        'avg': round(sum(salaries) / len(salaries), 1),
                        'min': round(salaries[0], 1),
                        'q1': round(salaries[q1_idx], 1),
                        'median': round(salaries[median_idx], 1),
                        'q3': round(salaries[q3_idx], 1),
                        'max': round(salaries[-1], 1),
                    })

        # 计算薪资区间计数
        all_jobs = Job.query.filter(Job.salary_avg > 0).all()
        for job in all_jobs:
            avg = job.salary_avg
            for sr in salary_ranges:
                if sr['min'] <= avg < sr['max']:
                    sr['count'] += 1
                    break

        return {
            'total_jobs': total_jobs,
            'total_companies': total_companies,
            'total_cities': total_cities,
            'avg_salary': avg_salary,
            'job_ranking': [
                {
                    'rank': i + 1,
                    'title': title,
                    'count': cnt,
                    'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
                }
                for i, (title, cnt, avg_sal) in enumerate(job_ranking)
            ],
            'city_employment': [
                {
                    'city': city,
                    'job_count': cnt,
                    'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
                    'company_count': companies,
                }
                for city, cnt, avg_sal, companies in city_employment
            ],
            'education_distribution': [
                {
                    'name': edu if edu else '未知',
                    'count': cnt,
                    'percentage': round(cnt / total_with_edu * 100, 1) if total_with_edu > 0 else 0,
                }
                for edu, cnt in edu_dist if cnt
            ],
            'experience_distribution': [
                {'name': exp if exp else '未知', 'count': cnt}
                for exp, cnt in exp_dist if cnt
            ],
            'salary_ranges': salary_ranges,
            'salary_breakdown': salary_breakdown,
        }
