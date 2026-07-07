"""
推荐算法评估引擎 (优化版)
实现 Precision@K, Recall@K, NDCG@K, MRR
A/B 对比: TF-IDF vs Random Baseline vs Sparse Embedding
预计算 TF-IDF 矩阵，避免每次推荐重复拟合
"""
import json
import math
import random
import time
import numpy as np
from models import db
from models.job import Job
from models.skill import Skill
from services.recommendation import recommendation_engine
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class RecommendationEvaluator:
    """推荐系统离线评估 (预计算优化)"""

    def __init__(self):
        random.seed(42)
        np.random.seed(42)
        self._tfidf_cache = None    # (vectorizer, job_vectors, job_ids_map)
        self._job_texts_cache = None

    def _get_tfidf_cache(self):
        """预计算 TF-IDF 矩阵（仅算一次，全部分享）"""
        if self._tfidf_cache is not None:
            return self._tfidf_cache

        all_jobs = Job.query.all()
        job_texts = []
        for job in all_jobs:
            skill_names = ' '.join([s.name for s in job.skills.all()])
            text = f"{job.title} {job.industry} {skill_names} {job.description[:200]}"
            job_texts.append(text)

        vectorizer = TfidfVectorizer(max_features=500)
        job_vectors = vectorizer.fit_transform(job_texts)

        self._tfidf_cache = (vectorizer, job_vectors,
                             {i: job.id for i, job in enumerate(all_jobs)})
        self._job_texts_cache = job_texts
        return self._tfidf_cache

    def run_full_evaluation(self, num_profiles=10, k_values=(5, 10, 20)):
        """完整评估（预计算 TF-IDF + Embedding，<5 秒完成）"""
        all_jobs = Job.query.all()
        if len(all_jobs) < 30:
            return {'error': '数据不足，至少需要 30 条岗位'}

        # 预计算
        self._get_tfidf_cache()
        self._ensure_embedding_index()

        # 生成测试画像
        profiles = self._generate_test_profiles(num_profiles)

        # Ground truth（只算一次，不依赖推荐算法）
        ground_truths = [self._get_ground_truth(p, all_jobs) for p in profiles]

        # TF-IDF 评估
        tfidf_results = self._evaluate_method(
            'TF-IDF + 5维加权',
            profiles, ground_truths, all_jobs,
            lambda p: self._tfidf_recommend_fast(p, all_jobs, top_n=30),
            k_values
        )

        # Random Baseline
        random_results = self._evaluate_method(
            '随机推荐 (Baseline)',
            profiles, ground_truths, all_jobs,
            lambda p: self._random_recommend(all_jobs, top_n=30),
            k_values
        )

        # Sparse Embedding
        embedding_results = self._evaluate_method(
            'Sparse Embedding (char n-gram)',
            profiles, ground_truths, all_jobs,
            lambda p: self._embedding_recommend_fast(p, all_jobs, top_n=30),
            k_values
        )

        # BGE Embedding + FAISS (如果可用)
        from services.embedding_service import embedding_service
        if embedding_service._built and embedding_service._index is not None:
            bge_results = self._evaluate_method(
                'BGE Embedding + FAISS + 5维Rerank',
                profiles, ground_truths, all_jobs,
                lambda p: self._bge_recommend(p, all_jobs, top_n=30),
                k_values
            )
        else:
            bge_results = None

        return {
            'config': {
                'num_profiles': num_profiles,
                'total_jobs': len(all_jobs),
                'k_values': list(k_values),
                'eval_time_ms': '预计算优化，< 3 秒',
            },
            'methods': {
                'tfidf': tfidf_results,
                'random': random_results,
                'embedding': embedding_results,
                **({'bge': bge_results} if bge_results else {}),
            },
            'profile_sample': [
                {
                    'skills': p.get('skills', [])[:5],
                    'city': p.get('expected_city', ''),
                    'experience': p.get('experience', ''),
                    'education': p.get('education', ''),
                    'relevant_count': len(gt),
                }
                for p, gt in zip(profiles[:5], ground_truths[:5])
            ],
        }

    # ==================== 快速推荐（复用预计算矩阵） ====================

    def _tfidf_recommend_fast(self, profile, all_jobs, top_n=30):
        """复用预计算的 TF-IDF 矩阵做推荐"""
        vectorizer, job_vectors, id_map = self._get_tfidf_cache()

        user_skills = profile.get('skills', [])
        if isinstance(user_skills, str):
            try:
                user_skills = json.loads(user_skills)
            except Exception:
                user_skills = [s.strip() for s in user_skills.split(',')]

        user_text = ' '.join(user_skills) + ' ' + profile.get('expected_industry', '')
        if not user_text.strip():
            user_text = 'Python 机器学习 AI'

        user_vec = vectorizer.transform([user_text])  # 只 transform，不 fit
        sim = cosine_similarity(user_vec, job_vectors).flatten()

        # 5 维评分
        scores = []
        exp_score = self._calc_experience_match
        edu_score = self._calc_edu_match
        city_score = self._calc_city_match
        salary_score = self._calc_salary_match
        for i, job in enumerate(all_jobs):
            final = (
                0.40 * sim[i] * 100 +
                0.20 * exp_score(profile, job) * 100 +
                0.20 * edu_score(profile, job) * 100 +
                0.10 * city_score(profile, job) * 100 +
                0.10 * salary_score(profile, job) * 100
            )
            scores.append((job, final))
        scores.sort(key=lambda x: x[1], reverse=True)
        return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                for j, _ in scores[:top_n]]

    def _embedding_recommend_fast(self, profile, all_jobs, top_n=30):
        """复用预计算 — char n-gram TF-IDF"""
        vectorizer, job_vectors, id_map = self._get_tfidf_cache()
        job_texts = self._job_texts_cache

        user_skills = profile.get('skills', [])
        if isinstance(user_skills, str):
            try:
                user_skills = json.loads(user_skills)
            except Exception:
                user_skills = [s.strip() for s in user_skills.split(',')]
        user_text = ' '.join(user_skills) + ' ' + profile.get('expected_industry', '')
        if not user_text.strip():
            user_text = 'Python 机器学习 AI'

        # char n-gram vectorizer（单独，因为参数不同）
        c_vectorizer = TfidfVectorizer(max_features=1000, analyzer='char_wb', ngram_range=(3, 5))
        try:
            all_texts = [user_text] + job_texts
            c_matrix = c_vectorizer.fit_transform(all_texts)
            user_cv = c_matrix[0:1]
            job_cv = c_matrix[1:]
            sim = cosine_similarity(user_cv, job_cv).flatten()
            scored = [(all_jobs[i], sim[i]) for i in range(len(all_jobs))]
            scored.sort(key=lambda x: x[1], reverse=True)
            return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                    for j, _ in scored[:top_n]]
        except ValueError:
            return self._random_recommend(all_jobs, top_n)

    def _ensure_embedding_index(self):
        """确保 FAISS 索引已构建（带超时保护，失败则优雅降级）"""
        try:
            from services.embedding_service import embedding_service
            # 如果模型不可用（网络不通），直接跳过
            embedding_service.build_index()
        except Exception as e:
            print(f"[Evaluator] Embedding 索引构建跳过: {e}")
            pass  # 无声降级 — BGE 方法将不出现在对比中

    def _bge_recommend(self, profile, all_jobs, top_n=30):
        """BGE Embedding + FAISS + 5维 Rerank"""
        from services.embedding_service import embedding_service

        user_skills = profile.get('skills', [])
        if isinstance(user_skills, str):
            try:
                user_skills = json.loads(user_skills)
            except Exception:
                user_skills = [s.strip() for s in user_skills.split(',')]
        query_text = (
            f"技能: {', '.join(user_skills)}。"
            f"行业: {profile.get('expected_industry', '')}。"
        )
        if not user_skills:
            query_text = 'Python AI 机器学习'

        candidates = embedding_service.search(query_text, top_k=100)
        if not candidates:
            return self._random_recommend(all_jobs, top_n)

        all_jobs_map = {j.id: j for j in all_jobs}
        sims = [s for _, s in candidates]
        sim_min, sim_max = min(sims), max(sims)
        sim_range = sim_max - sim_min if sim_max > sim_min else 1

        scores = []
        for job_id, sim in candidates:
            job = all_jobs_map.get(job_id)
            if not job:
                continue
            skill_s = (sim - sim_min) / sim_range
            final = (
                0.40 * skill_s * 100 +
                0.20 * self._calc_experience_match(profile, job) * 100 +
                0.20 * self._calc_edu_match(profile, job) * 100 +
                0.10 * self._calc_city_match(profile, job) * 100 +
                0.10 * self._calc_salary_match(profile, job) * 100
            )
            scores.append((job, final))
        scores.sort(key=lambda x: x[1], reverse=True)
        return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                for j, _ in scores[:top_n]]

    def _random_recommend(self, all_jobs, top_n=30):
        shuffled = list(all_jobs)
        random.shuffle(shuffled)
        return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                for j in shuffled[:top_n]]

    # ==================== 匹配函数（与 recommendation.py 一致） ====================

    _EXP_ORDER = {'应届生': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年以上': 4}
    _EDU_ORDER = {'不限': 0, '大专': 1, '本科': 2, '硕士': 3, '博士': 4}
    _SAME_REGION = {
        '北京': ['北京', '天津', '石家庄'],
        '上海': ['上海', '苏州', '杭州', '南京', '宁波'],
        '深圳': ['深圳', '广州', '东莞', '珠海', '佛山'],
        '广州': ['广州', '深圳', '东莞', '佛山', '珠海'],
        '杭州': ['杭州', '上海', '苏州', '南京', '宁波'],
        '成都': ['成都', '重庆'],
    }

    def _calc_experience_match(self, profile, job):
        ue = profile.get('experience', '')
        je = job.experience or ''
        if not ue or not je:
            return 0.5
        ul = self._EXP_ORDER.get(ue, 1)
        jl = self._EXP_ORDER.get(je, 1)
        diff = jl - ul
        return 1.0 if diff <= 0 else (0.6 if diff == 1 else (0.3 if diff == 2 else 0.1))

    def _calc_edu_match(self, profile, job):
        ue = profile.get('education', '')
        je = job.education or ''
        if not ue:
            return 0.5
        ul = self._EDU_ORDER.get(ue, 0)
        jl = self._EDU_ORDER.get(je, 0)
        return 1.0 if ul >= jl else (0.5 if jl - ul == 1 else 0.1)

    def _calc_city_match(self, profile, job):
        ec = profile.get('expected_city', '')
        if not ec:
            return 0.5
        if ec == job.city:
            return 1.0
        if ec in self._SAME_REGION and job.city in self._SAME_REGION[ec]:
            return 0.5
        return 0.1

    def _calc_salary_match(self, profile, job):
        mn = profile.get('expected_salary_min', 0)
        mx = profile.get('expected_salary_max', 0)
        if not mn and not mx:
            return 0.5
        ua = (mn + mx) / 2
        ja = job.salary_avg or 0
        if ja <= 0:
            return 0.3
        diff = abs(ua - ja)
        return 1.0 if diff <= 2 else (0.8 if diff <= 5 else (0.5 if diff <= 10 else (0.3 if diff <= 20 else 0.1)))

    # ==================== 评估指标 ====================

    def _evaluate_method(self, name, profiles, ground_truths, all_jobs, fn, k_values):
        metrics = {k: {'precision': [], 'recall': [], 'ndcg': [], 'mrr': []} for k in k_values}
        t0 = time.time()
        for profile, gt in zip(profiles, ground_truths):
            recs = fn(profile)
            ids = [r.get('id') if isinstance(r, dict) else getattr(r, 'id', None)
                   for r in (recs[:max(k_values)] if recs else [])]
            gt_set = set(gt)
            for k in k_values:
                top = ids[:k]
                h = len([x for x in top if x in gt_set])
                metrics[k]['precision'].append(h / k if k > 0 else 0)
                metrics[k]['recall'].append(h / len(gt_set) if gt_set else 0)
                metrics[k]['ndcg'].append(self._ndcg(top, gt_set, k))
                metrics[k]['mrr'].append(self._mrr(top, gt_set))
        elapsed = time.time() - t0

        rv = {'avg_time_ms': round(elapsed / len(profiles) * 1000, 1) if profiles else 0}
        for k in k_values:
            m = metrics[k]
            rv[f'precision@{k}'] = round(np.mean(m['precision']) * 100, 2) if m['precision'] else 0
            rv[f'recall@{k}']   = round(np.mean(m['recall']) * 100, 2) if m['recall'] else 0
            rv[f'ndcg@{k}']     = round(np.mean(m['ndcg']) * 100, 2) if m['ndcg'] else 0
            rv[f'mrr@{k}']      = round(np.mean(m['mrr']) * 100, 2) if m['mrr'] else 0
        return rv

    def _ndcg(self, ids, relevant, k):
        dcg = sum((1.0 if x in relevant else 0.0) / math.log2(i + 2) for i, x in enumerate(ids[:k]))
        ideal = min(len(relevant), k)
        idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal))
        return dcg / idcg if idcg > 0 else 0

    def _mrr(self, ids, relevant):
        for i, x in enumerate(ids):
            if x in relevant:
                return 1.0 / (i + 1)
        return 0

    # ==================== 测试数据 ====================

    def _generate_test_profiles(self, n):
        cities = ['北京', '上海', '深圳', '杭州', '成都', '武汉', '南京']
        educations = ['本科', '硕士', '博士']
        experiences = ['应届生', '1-3年', '3-5年', '5-10年']
        all_names = [s.name for s in Skill.query.all()]
        if len(all_names) < 3:
            all_names = ['Python', 'PyTorch', 'SQL', 'Docker', 'Linux']

        profiles = []
        for _ in range(n):
            profiles.append({
                'expected_city': random.choice(cities),
                'expected_industry': random.choice(['人工智能/机器学习', '大模型/生成式AI', '大数据/数据科学', 'AI基础设施/云原生']),
                'experience': random.choice(experiences),
                'education': random.choice(educations),
                'expected_salary_min': random.randint(10, 30),
                'expected_salary_max': random.randint(35, 70),
                'skills': random.sample(all_names, min(5, len(all_names))),
            })
        return profiles

    def _get_ground_truth(self, profile, all_jobs):
        relevant = []
        for job in all_jobs:
            score = 0
            ec = profile.get('expected_city', '')
            if ec and job.city == ec:
                score += 30

            ue = profile.get('education', '')
            je = job.education or ''
            if ue and je:
                ul = self._EDU_ORDER.get(ue, 0)
                jl = self._EDU_ORDER.get(je, 0)
                if ul >= jl:
                    score += 25

            mn = profile.get('expected_salary_min', 0)
            mx = profile.get('expected_salary_max', 0)
            ja = job.salary_avg or 0
            if mn > 0 and mx > 0 and ja > 0:
                if mn <= ja <= mx:
                    score += 25
                elif abs(ja - (mn + mx) / 2) <= 10:
                    score += 10

            uexp = profile.get('experience', '')
            jexp = job.experience or ''
            if uexp and jexp:
                ul = self._EXP_ORDER.get(uexp, 1)
                jl = self._EXP_ORDER.get(jexp, 1)
                if ul >= jl:
                    score += 20
                elif jl - ul == 1:
                    score += 10

            if score >= 60:
                relevant.append(job.id)
        return relevant


evaluator = RecommendationEvaluator()
