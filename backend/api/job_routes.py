"""
岗位数据 API 路由
"""
from flask import Blueprint, request, jsonify
from models import db
from models.job import Job
from models.skill import Skill
from services.data_cleaning import batch_clean_jobs
from seed_data import generate_seed_data
from sqlalchemy import func

job_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')


@job_bp.route('', methods=['GET'])
def get_jobs():
    """获取岗位列表（支持分页和筛选）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    city = request.args.get('city', '')
    keyword = request.args.get('keyword', '')
    industry = request.args.get('industry', '')
    experience = request.args.get('experience', '')
    education = request.args.get('education', '')
    salary_min = request.args.get('salary_min', 0, type=int)
    salary_max = request.args.get('salary_max', 0, type=int)
    sort_by = request.args.get('sort_by', 'created_at')  # created_at, salary_avg

    query = Job.query

    # 筛选条件
    if city:
        query = query.filter(Job.city == city)
    if keyword:
        search = f'%{keyword}%'
        query = query.filter(
            db.or_(
                Job.title.like(search),
                Job.company.like(search),
                Job.description.like(search),
                Job.requirements.like(search),
            )
        )
    if industry:
        query = query.filter(Job.industry == industry)
    if experience:
        query = query.filter(Job.experience == experience)
    if education:
        query = query.filter(Job.education == education)
    if salary_min > 0:
        query = query.filter(Job.salary_avg >= salary_min)
    if salary_max > 0:
        query = query.filter(Job.salary_avg <= salary_max)

    # 排序
    if sort_by == 'salary_avg':
        query = query.order_by(Job.salary_avg.desc())
    else:
        query = query.order_by(Job.created_at.desc())

    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    jobs = pagination.items

    return jsonify({
        'code': 200,
        'data': {
            'jobs': [job.to_dict() for job in jobs],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'total_pages': pagination.pages,
        }
    })


@job_bp.route('/<int:job_id>', methods=['GET'])
def get_job_detail(job_id):
    """获取岗位详情"""
    job = Job.query.get(job_id)
    if not job:
        return jsonify({'code': 404, 'message': '岗位不存在'}), 404

    return jsonify({
        'code': 200,
        'data': job.to_detail_dict()
    })


@job_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取岗位统计概览"""
    total_jobs = Job.query.count()
    total_companies = db.session.query(func.count(func.distinct(Job.company))).scalar()
    total_cities = db.session.query(func.count(func.distinct(Job.city))).scalar()
    avg_salary = db.session.query(func.avg(Job.salary_avg)).scalar() or 0

    # 热门岗位 Top 8
    hot_jobs = db.session.query(
        Job.title, func.count(Job.id)
    ).group_by(Job.title).order_by(func.count(Job.id).desc()).limit(8).all()

    # 薪资区间分布
    salary_ranges = [
        {'range': '5K以下', 'count': Job.query.filter(Job.salary_avg < 5).count()},
        {'range': '5-10K', 'count': Job.query.filter(Job.salary_avg >= 5, Job.salary_avg < 10).count()},
        {'range': '10-15K', 'count': Job.query.filter(Job.salary_avg >= 10, Job.salary_avg < 15).count()},
        {'range': '15-20K', 'count': Job.query.filter(Job.salary_avg >= 15, Job.salary_avg < 20).count()},
        {'range': '20-30K', 'count': Job.query.filter(Job.salary_avg >= 20, Job.salary_avg < 30).count()},
        {'range': '30-50K', 'count': Job.query.filter(Job.salary_avg >= 30, Job.salary_avg < 50).count()},
        {'range': '50K以上', 'count': Job.query.filter(Job.salary_avg >= 50).count()},
    ]

    return jsonify({
        'code': 200,
        'data': {
            'total_jobs': total_jobs,
            'total_companies': total_companies,
            'total_cities': total_cities,
            'avg_salary': round(float(avg_salary), 1),
            'hot_jobs': [{'name': t, 'count': c} for t, c in hot_jobs],
            'salary_ranges': salary_ranges,
        }
    })


@job_bp.route('/filters', methods=['GET'])
def get_filter_options():
    """获取筛选选项"""
    cities = [r[0] for r in db.session.query(Job.city).distinct().all()]
    industries = [r[0] for r in db.session.query(Job.industry).distinct().all()]
    experiences = [r[0] for r in db.session.query(Job.experience).distinct().all()]
    educations = [r[0] for r in db.session.query(Job.education).distinct().all()]

    return jsonify({
        'code': 200,
        'data': {
            'cities': sorted(cities),
            'industries': sorted(industries),
            'experiences': experiences,
            'educations': educations,
        }
    })


@job_bp.route('/scrape', methods=['POST'])
def trigger_scrape():
    """触发数据采集"""
    try:
        count = request.json.get('count', 500) if request.is_json else 500
        count = min(count, 1000)

        # 生成模拟数据
        raw_jobs = generate_seed_data(count)
        cleaned_jobs = batch_clean_jobs(raw_jobs)

        # 入库
        added = 0
        for jd in cleaned_jobs:
            existing = Job.query.filter_by(
                title=jd['title'],
                company=jd['company'],
                city=jd['city']
            ).first()

            if not existing:
                job = Job(
                    title=jd['title'],
                    company=jd['company'],
                    city=jd['city'],
                    district=jd.get('district', ''),
                    salary_min=jd['salary_min'],
                    salary_max=jd['salary_max'],
                    salary_avg=jd['salary_avg'],
                    experience=jd['experience'],
                    education=jd['education'],
                    description=jd.get('description', ''),
                    requirements=jd.get('requirements', ''),
                    industry=jd.get('industry', ''),
                    job_type=jd.get('job_type', '全职'),
                    source=jd.get('source', ''),
                    source_url=jd.get('source_url', ''),
                    publish_date=jd.get('publish_date'),
                )
                db.session.add(job)
                db.session.flush()

                # 关联技能
                for skill_name in jd.get('skills', []):
                    skill = Skill.query.filter_by(name=skill_name).first()
                    if not skill:
                        from utils.text_processor import get_skill_category
                        skill = Skill(
                            name=skill_name,
                            category=get_skill_category(skill_name),
                            frequency=0,
                            avg_salary=0
                        )
                        db.session.add(skill)
                        db.session.flush()

                    skill.frequency += 1
                    job.skills.append(skill)

                added += 1

        db.session.commit()

        # 更新技能平均薪资
        skills = Skill.query.all()
        for skill in skills:
            job_count = skill.jobs.count()
            if job_count > 0:
                total_salary = sum(j.salary_avg for j in skill.jobs.all())
                skill.avg_salary = round(total_salary / job_count, 1)
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': f'数据采集完成！共生成 {added} 条岗位数据',
            'data': {'total_generated': len(cleaned_jobs), 'added': added}
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': f'数据采集失败: {str(e)}'}), 500
