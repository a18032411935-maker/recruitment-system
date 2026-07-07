"""
智能岗位推荐引擎
基于内容的推荐：TF-IDF + 余弦相似度 + 多维度加权
"""
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from models import db
from models.job import Job
from models.skill import Skill
from models.user import UserProfile


class RecommendationEngine:
    """岗位推荐引擎

    最终得分 = 0.40 × 技能匹配 + 0.20 × 经验匹配 + 0.20 × 学历匹配 + 0.10 × 城市匹配 + 0.10 × 薪资匹配
    """

    def __init__(self):
        # 权重设计说明：
        # 技能 40% —— 核心维度，技能是否对口直接决定胜任力
        # 经验 20% —— 工作年限匹配，影响岗位层次定位
        # 学历 20% —— 学历是否达标，反映基础门槛
        # 城市 10% —— 地域偏好，影响求职意愿
        # 薪资 10% —— 薪资期望与岗位提供的差距
        self.skill_weight = 0.40
        self.experience_weight = 0.20
        self.edu_weight = 0.20
        self.city_weight = 0.10
        self.salary_weight = 0.10

    @property
    def weights(self):
        """返回权重字典，供前端展示公式"""
        return {
            'skill_weight': self.skill_weight,
            'experience_weight': self.experience_weight,
            'education_weight': self.edu_weight,
            'city_weight': self.city_weight,
            'salary_weight': self.salary_weight,
        }

    def recommend(self, profile, top_n=20):
        """根据用户画像推荐岗位"""
        all_jobs = Job.query.all()
        if not all_jobs:
            return [], self.weights

        # 构建岗位特征文本（用于 TF-IDF 技能匹配）
        job_texts = []
        for job in all_jobs:
            skill_names = ' '.join([s.name for s in job.skills.all()])
            text = f"{job.title} {job.industry} {skill_names} {job.description[:200]}"
            job_texts.append(text)

        # 解析用户技能
        user_skills = []
        if isinstance(profile.get('skills'), str):
            try:
                user_skills = json.loads(profile['skills'])
            except (json.JSONDecodeError, TypeError):
                user_skills = [s.strip() for s in profile.get('skills', '').split(',') if s.strip()]
        else:
            user_skills = profile.get('skills', [])

        user_text = ' '.join(user_skills) + ' ' + profile.get('expected_industry', '')
        if not user_text.strip():
            user_text = '计算机 互联网'

        # TF-IDF 向量化 → 技能语义匹配
        all_texts = [user_text] + job_texts
        vectorizer = TfidfVectorizer(max_features=500)
        try:
            tfidf_matrix = vectorizer.fit_transform(all_texts)
        except ValueError:
            return self._fallback_recommend(profile, all_jobs, top_n), self.weights

        user_vector = tfidf_matrix[0:1]
        job_vectors = tfidf_matrix[1:]

        content_sim = cosine_similarity(user_vector, job_vectors).flatten()

        # 计算各维度得分
        scores = []
        for i, job in enumerate(all_jobs):
            skill_score = content_sim[i]                               # 0~1
            experience_score = self._calc_experience_match(profile, job)  # 0~1
            edu_score = self._calc_edu_match(profile, job)             # 0~1
            city_score = self._calc_city_match(profile, job)           # 0~1
            salary_score = self._calc_salary_match(profile, job)       # 0~1

            final_score = (
                self.skill_weight * skill_score * 100 +
                self.experience_weight * experience_score * 100 +
                self.edu_weight * edu_score * 100 +
                self.city_weight * city_score * 100 +
                self.salary_weight * salary_score * 100
            )

            scores.append({
                'job': job,
                'score': round(final_score, 1),
                'skill_match': round(skill_score * 100, 1),
                'experience_match': round(experience_score * 100, 1),
                'education_match': round(edu_score * 100, 1),
                'city_match': round(city_score * 100, 1),
                'salary_match': round(salary_score * 100, 1),
            })

        scores.sort(key=lambda x: x['score'], reverse=True)

        results = []
        for item in scores[:top_n]:
            if item['score'] > 5:
                job_dict = item['job'].to_dict()
                job_dict['match_score'] = item['score']
                job_dict['match_detail'] = {
                    'skill_match': item['skill_match'],
                    'experience_match': item['experience_match'],
                    'education_match': item['education_match'],
                    'city_match': item['city_match'],
                    'salary_match': item['salary_match'],
                }
                results.append(job_dict)

        return results, self.weights

    def _calc_experience_match(self, profile, job):
        """计算经验匹配度

        经验层级映射：
          应届生=0, 1-3年=1, 3-5年=2, 5-10年=3, 10年以上=4
        匹配逻辑：用户经验不低于岗位要求即为高匹配；
                 差一档为中等匹配；差两档以上为低匹配。
        """
        user_exp = profile.get('experience', '')
        exp_order = {'应届生': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年以上': 4}

        if not user_exp or not job.experience:
            return 0.5  # 任一方未提供经验信息，给中性分

        user_level = exp_order.get(user_exp, 1)
        job_level = exp_order.get(job.experience, 1)

        diff = job_level - user_level  # 正值表示岗位要求高用户经验

        if diff <= 0:        # 用户经验 >= 岗位要求 → 完全胜任或超额
            return 1.0
        elif diff == 1:      # 差一档（如要求3-5年但用户只有1-3年）
            return 0.6
        elif diff == 2:      # 差两档
            return 0.3
        else:                # 差三档以上
            return 0.1

    def _calc_salary_match(self, profile, job):
        """计算薪资匹配度"""
        user_min = profile.get('expected_salary_min', 0)
        user_max = profile.get('expected_salary_max', 0)

        if not user_min and not user_max:
            return 0.5  # 用户未设薪资期望，给中等分

        user_avg = (user_min + user_max) / 2
        job_avg = job.salary_avg or (job.salary_min + job.salary_max) / 2

        if job_avg <= 0:
            return 0.3

        # 薪资越接近越匹配
        diff = abs(user_avg - job_avg)
        if diff <= 2:
            return 1.0
        elif diff <= 5:
            return 0.8
        elif diff <= 10:
            return 0.5
        elif diff <= 20:
            return 0.3
        else:
            return 0.1

    def _calc_city_match(self, profile, job):
        """计算城市匹配度"""
        expected_city = profile.get('expected_city', '')
        if not expected_city:
            return 0.5

        if expected_city == job.city:
            return 1.0

        # 同区域城市给部分分数
        same_region = {
            '北京': ['北京', '天津', '石家庄'],
            '上海': ['上海', '苏州', '杭州', '南京', '宁波'],
            '深圳': ['深圳', '广州', '东莞', '珠海', '佛山'],
            '广州': ['广州', '深圳', '东莞', '佛山', '珠海'],
            '杭州': ['杭州', '上海', '苏州', '南京', '宁波'],
            '成都': ['成都', '重庆'],
        }

        if expected_city in same_region:
            if job.city in same_region[expected_city]:
                return 0.5

        return 0.1

    def _calc_edu_match(self, profile, job):
        """计算学历匹配度"""
        user_edu = profile.get('education', '')
        if not user_edu:
            return 0.5

        edu_order = {'不限': 0, '大专': 1, '本科': 2, '硕士': 3, '博士': 4}
        user_level = edu_order.get(user_edu, 0)
        job_level = edu_order.get(job.education, 0)

        # 用户学历 >= 岗位要求即为匹配
        if user_level >= job_level:
            return 1.0
        elif job_level - user_level == 1:
            return 0.5
        else:
            return 0.1

    def _fallback_recommend(self, profile, all_jobs, top_n):
        """备选推荐方案：不使用 TF-IDF，仅基于显式特征匹配"""
        results = []
        for job in all_jobs:
            experience_score = self._calc_experience_match(profile, job)
            edu_score = self._calc_edu_match(profile, job)
            city_score = self._calc_city_match(profile, job)
            salary_score = self._calc_salary_match(profile, job)

            # 无技能文本时权重重新分配：经验30% + 学历30% + 城市20% + 薪资20%
            score = (
                0.30 * experience_score * 100 +
                0.30 * edu_score * 100 +
                0.20 * city_score * 100 +
                0.20 * salary_score * 100
            )

            results.append({
                'job': job,
                'score': round(score, 1),
                'skill_match': 0,
                'experience_match': round(experience_score * 100, 1),
                'education_match': round(edu_score * 100, 1),
                'city_match': round(city_score * 100, 1),
                'salary_match': round(salary_score * 100, 1),
            })

        results.sort(key=lambda x: x['score'], reverse=True)
        return [{
            **item['job'].to_dict(),
            'match_score': item['score'],
            'match_detail': {
                'skill_match': item['skill_match'],
                'experience_match': item['experience_match'],
                'education_match': item['education_match'],
                'city_match': item['city_match'],
                'salary_match': item['salary_match'],
            }
        } for item in results[:top_n] if item['score'] > 5]


    def recommend_embedding(self, profile, top_n=20, recall_k=200):
        """
        两阶段检索: Embedding 召回 → 5维 Rerank

        Stage 1 — FAISS 语义召回:
          - 将用户画像文本 embed 为向量
          - 在预建索引中检索 Top-K 候选岗位 (recall_k)

        Stage 2 — 5维加权 Rerank:
          - 对召回候选逐项计算: 技能40% + 经验20% + 学历20% + 城市10% + 薪资10%
          - 按最终得分排序，返回 Top-N

        优势:
          - FAISS 在 10万+ 规模下毫秒级检索
          - Embedding 捕获语义 (如 "Python开发" ≈ "Django工程师")
          - Rerank 保证显式特征的精确匹配
        """
        from services.embedding_service import embedding_service

        # Stage 1: FAISS 语义召回
        user_skills = []
        if isinstance(profile.get('skills'), str):
            try:
                user_skills = json.loads(profile['skills'])
            except (json.JSONDecodeError, TypeError):
                user_skills = [s.strip() for s in profile.get('skills', '').split(',') if s.strip()]
        else:
            user_skills = profile.get('skills', [])

        query_text = (
            f"技能: {', '.join(user_skills)}。"
            f"行业: {profile.get('expected_industry', '')}。"
            f"城市: {profile.get('expected_city', '')}。"
            f"经验: {profile.get('experience', '')}。"
        )
        if not user_skills:
            query_text = profile.get('expected_industry', 'Python AI 机器学习')

        # FAISS 检索 top recall_k 候选
        candidates = embedding_service.search(query_text, top_k=recall_k)

        if not candidates:
            # Fallback: 如果索引未构建，回退到 TF-IDF
            return self.recommend(profile, top_n=top_n)

        # 构建 id → Job 映射
        all_jobs_map = {j.id: j for j in Job.query.filter(
            Job.id.in_([c[0] for c in candidates])
        ).all()}

        # 归一化 embedding 相似度到 [0,1]
        sims = [s for _, s in candidates]
        sim_min, sim_max = min(sims), max(sims)
        sim_range = sim_max - sim_min if sim_max > sim_min else 1

        # Stage 2: 5维 Rerank
        scores = []
        for job_id, sim in candidates:
            job = all_jobs_map.get(job_id)
            if not job:
                continue

            # 语义相似度映射到 0~1
            skill_score = (sim - sim_min) / sim_range

            experience_score = self._calc_experience_match(profile, job)
            edu_score = self._calc_edu_match(profile, job)
            city_score = self._calc_city_match(profile, job)
            salary_score = self._calc_salary_match(profile, job)

            final = (
                self.skill_weight * skill_score * 100 +
                self.experience_weight * experience_score * 100 +
                self.edu_weight * edu_score * 100 +
                self.city_weight * city_score * 100 +
                self.salary_weight * salary_score * 100
            )

            scores.append({
                'job': job,
                'score': round(final, 1),
                'skill_match': round(skill_score * 100, 1),
                'experience_match': round(experience_score * 100, 1),
                'education_match': round(edu_score * 100, 1),
                'city_match': round(city_score * 100, 1),
                'salary_match': round(salary_score * 100, 1),
            })

        scores.sort(key=lambda x: x['score'], reverse=True)

        results = []
        for item in scores[:top_n]:
            if item['score'] > 5:
                job_dict = item['job'].to_dict()
                job_dict['match_score'] = item['score']
                job_dict['match_detail'] = {
                    'skill_match': item['skill_match'],
                    'experience_match': item['experience_match'],
                    'education_match': item['education_match'],
                    'city_match': item['city_match'],
                    'salary_match': item['salary_match'],
                }
                results.append(job_dict)

        return results, self.weights


recommendation_engine = RecommendationEngine()
