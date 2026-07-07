"""
岗位推荐 API 路由
"""
import json
from flask import Blueprint, request, jsonify
from models import db
from models.job import Job
from models.user import UserProfile
from services.recommendation import recommendation_engine

recommend_bp = Blueprint('recommend', __name__, url_prefix='/api/recommend')


@recommend_bp.route('', methods=['POST'])
def recommend_jobs():
    """提交用户画像，获取推荐岗位"""
    try:
        profile = request.json
        if not profile:
            return jsonify({'code': 400, 'message': '请提供用户画像'}), 400

        # 保存用户画像
        user_profile = UserProfile(
            expected_city=profile.get('expected_city', ''),
            expected_industry=profile.get('expected_industry', ''),
            experience=profile.get('experience', ''),
            education=profile.get('education', ''),
            skills=json.dumps(profile.get('skills', []), ensure_ascii=False),
            expected_salary_min=profile.get('expected_salary_min', 0),
            expected_salary_max=profile.get('expected_salary_max', 0),
        )
        db.session.add(user_profile)
        db.session.commit()

        # 执行推荐 (支持 method 参数: 'tfidf' | 'embedding')
        top_n = profile.get('top_n', 20)
        method = profile.get('method', 'tfidf')

        if method == 'embedding':
            results, weights = recommendation_engine.recommend_embedding(
                profile, top_n=top_n, recall_k=200
            )
            algo_name = '两阶段检索 (Embedding召回 + 5维Rerank)'
            algo_formula = (
                '最终得分 = 0.40 × 语义相似度(BGE Embedding + FAISS) '
                '+ 0.20 × 经验匹配 + 0.20 × 学历匹配 '
                '+ 0.10 × 城市匹配 + 0.10 × 薪资匹配'
            )
        else:
            results, weights = recommendation_engine.recommend(profile, top_n=top_n)
            algo_name = '多维度加权评分'
            algo_formula = (
                '最终得分 = 0.40 × 技能匹配 + 0.20 × 经验匹配 '
                '+ 0.20 × 学历匹配 + 0.10 × 城市匹配 + 0.10 × 薪资匹配'
            )

        return jsonify({
            'code': 200,
            'data': {
                'profile_id': user_profile.id,
                'recommendations': results,
                'total': len(results),
                'algorithm': {
                    'name': algo_name,
                    'formula': algo_formula,
                    'weights': {
                        'skill': 0.40,
                        'experience': 0.20,
                        'education': 0.20,
                        'city': 0.10,
                        'salary': 0.10,
                    },
                    'dimensions': [
                        {'name': '技能匹配', 'weight': 0.40, 'icon': 'code',
                         'desc': 'BGE Embedding (sentence-transformers) + FAISS 语义检索' if method == 'embedding'
                                else 'TF-IDF 语义相似度 + 技能标签交集'},
                        {'name': '经验匹配', 'weight': 0.20, 'icon': 'clock', 'desc': '工作年限层级匹配'},
                        {'name': '学历匹配', 'weight': 0.20, 'icon': 'book', 'desc': '学历达标判定'},
                        {'name': '城市匹配', 'weight': 0.10, 'icon': 'location', 'desc': '城市及同区域匹配'},
                        {'name': '薪资匹配', 'weight': 0.10, 'icon': 'money', 'desc': '期望薪资与岗位薪资差距'},
                    ],
                }
            }
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': f'推荐失败: {str(e)}'}), 500


@recommend_bp.route('/similar-jobs/<int:job_id>', methods=['GET'])
def similar_jobs(job_id):
    """获取相似岗位"""
    job = Job.query.get(job_id)
    if not job:
        return jsonify({'code': 404, 'message': '岗位不存在'}), 404

    # 基于同行业、同技能获取相似岗位
    job_skills = set(s.id for s in job.skills.all())

    all_jobs = Job.query.filter(
        Job.id != job_id,
        Job.industry == job.industry
    ).all()

    similar = []
    for other in all_jobs:
        other_skills = set(s.id for s in other.skills.all())
        common = len(job_skills & other_skills)
        total = len(job_skills | other_skills)
        similarity = common / total if total > 0 else 0

        if similarity > 0.2:
            job_dict = other.to_dict()
            job_dict['similarity'] = round(similarity * 100, 1)
            similar.append(job_dict)

    similar.sort(key=lambda x: x['similarity'], reverse=True)

    return jsonify({
        'code': 200,
        'data': similar[:10]
    })
