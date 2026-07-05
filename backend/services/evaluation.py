"""
推荐算法评估引擎
实现 Precision@K, Recall@K, NDCG@K, MRR 等标准信息检索指标
并包含 TF-IDF vs Random Baseline vs Sparse Embedding 的 A/B 对比实验
"""
import json
import math
import random
import time
import numpy as np
from collections import defaultdict
from models import db
from models.job import Job
from models.skill import Skill
from services.recommendation import recommendation_engine
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import func


class RecommendationEvaluator:
    """推荐系统离线评估"""

    def __init__(self):
        random.seed(42)
        np.random.seed(42)

    def run_full_evaluation(self, num_profiles=30, k_values=(5, 10, 20)):
        """
        完整评估流程:
        1. 生成 N 个随机用户画像
        2. 用 TF-IDF 推荐 / 随机推荐 / Sparse Embedding 三种方法评分
        3. 计算 Precision@K, Recall@K, NDCG@K, MRR
        4. 返回对比结果
        """
        all_jobs = Job.query.all()
        if len(all_jobs) < 50:
            return {'error': '数据不足，至少需要 50 条岗位'}

        profiles = self._generate_test_profiles(num_profiles)
        ground_truths = [self._get_ground_truth(p, all_jobs) for p in profiles]

        tfidf_results = self._evaluate_method(
            'TF-IDF + 5维加权', profiles, ground_truths, all_jobs,
            lambda p: recommendation_engine.recommend(p, top_n=30)[0],
            k_values
        )

        random_results = self._evaluate_method(
            '随机推荐 (Baseline)', profiles, ground_truths, all_jobs,
            lambda p: self._random_recommend(p, all_jobs, top_n=30),
            k_values
        )

        embedding_results = self._evaluate_method(
            'Sparse Embedding (字符级 n-gram)', profiles, ground_truths, all_jobs,
            lambda p: self._embedding_recommend(p, all_jobs, top_n=30),
            k_values
        )

        return {
            'config': {
                'num_profiles': num_profiles,
                'total_jobs': len(all_jobs),
                'k_values': list(k_values),
            },
            'methods': {
                'tfidf': tfidf_results,
                'random': random_results,
                'embedding': embedding_results,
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

    # ==================== 评估指标 ====================

    def _evaluate_method(self, name, profiles, ground_truths, all_jobs, recommend_fn, k_values):
        """计算某个推荐方法的所有指标"""
        all_metrics = {k: {'precision': [], 'recall': [], 'ndcg': [], 'mrr': []} for k in k_values}

        avg_time = 0
        for i, (profile, gt) in enumerate(zip(profiles, ground_truths)):
            t0 = time.time()
            recommendations = recommend_fn(profile)
            if isinstance(recommendations, list):
                ids_only = [r.get('id') for r in recommendations[:max(k_values)]]
            else:
                ids_only = [r.get('id') for r in recommendations[:max(k_values)]]
            avg_time += (time.time() - t0)

            gt_set = set(gt)
            for k in k_values:
                top_k = ids_only[:k]
                hits = len([x for x in top_k if x in gt_set])

                all_metrics[k]['precision'].append(hits / k if k > 0 else 0)
                all_metrics[k]['recall'].append(hits / len(gt_set) if len(gt_set) > 0 else 0)
                all_metrics[k]['ndcg'].append(self._ndcg_at_k(top_k, gt_set, k))
                all_metrics[k]['mrr'].append(self._mrr_at_k(top_k, gt_set))

        avg_time = avg_time / len(profiles) if profiles else 0

        result = {'avg_time_ms': round(avg_time * 1000, 1)}
        for k in k_values:
            metrics = all_metrics[k]
            result[f'precision@{k}'] = round(np.mean(metrics['precision']) * 100, 2) if metrics['precision'] else 0
            result[f'recall@{k}'] = round(np.mean(metrics['recall']) * 100, 2) if metrics['recall'] else 0
            result[f'ndcg@{k}'] = round(np.mean(metrics['ndcg']) * 100, 2) if metrics['ndcg'] else 0
            result[f'mrr@{k}'] = round(np.mean(metrics['mrr']) * 100, 2) if metrics['mrr'] else 0

        result['precision_all'] = {str(k): result[f'precision@{k}'] for k in k_values}
        result['ndcg_all'] = {str(k): result[f'ndcg@{k}'] for k in k_values}

        return result

    def _ndcg_at_k(self, recommended_ids, relevant_set, k):
        """Normalized Discounted Cumulative Gain"""
        dcg = 0.0
        for i, item_id in enumerate(recommended_ids[:k]):
            rel = 1.0 if item_id in relevant_set else 0.0
            dcg += rel / math.log2(i + 2)  # i+2 because i starts at 0

        # Ideal DCG: all relevant items at the top
        ideal_rel_count = min(len(relevant_set), k)
        idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_rel_count))

        return dcg / idcg if idcg > 0 else 0.0

    def _mrr_at_k(self, recommended_ids, relevant_set):
        """Mean Reciprocal Rank"""
        for i, item_id in enumerate(recommended_ids):
            if item_id in relevant_set:
                return 1.0 / (i + 1)
        return 0.0

    # ==================== 推荐方法 ====================

    def _random_recommend(self, profile, all_jobs, top_n=30):
        """Baseline: 随机推荐"""
        shuffled = list(all_jobs)
        random.shuffle(shuffled)
        return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                for j in shuffled[:top_n]]

    def _embedding_recommend(self, profile, all_jobs, top_n=30):
        """Sparse Embedding: 字符级 3-gram TF-IDF（比词级 TF-IDF 更细粒度）"""
        user_skills = profile.get('skills', [])
        if isinstance(user_skills, str):
            try:
                user_skills = json.loads(user_skills)
            except Exception:
                user_skills = [s.strip() for s in user_skills.split(',')]

        user_text = ' '.join(user_skills) + ' ' + profile.get('expected_industry', '')
        if not user_text.strip():
            user_text = 'Python 机器学习 AI'

        job_texts = []
        for job in all_jobs:
            skill_names = ' '.join([s.name for s in job.skills.all()])
            text = f"{job.title} {job.industry} {skill_names} {job.description[:200]}"
            job_texts.append(text)

        # Use character n-gram (3-5) for finer-grained matching
        vectorizer = TfidfVectorizer(
            max_features=1000,
            analyzer='char_wb',
            ngram_range=(3, 5)
        )
        try:
            all_texts = [user_text] + job_texts
            tfidf_matrix = vectorizer.fit_transform(all_texts)
            user_vec = tfidf_matrix[0:1]
            job_vecs = tfidf_matrix[1:]
            sim = cosine_similarity(user_vec, job_vecs).flatten()

            scored = [(all_jobs[i], sim[i]) for i in range(len(all_jobs))]
            scored.sort(key=lambda x: x[1], reverse=True)
            return [{'id': j.id, 'title': j.title, 'city': j.city, 'salary_avg': j.salary_avg}
                    for j, _ in scored[:top_n]]
        except ValueError:
            return self._random_recommend(profile, all_jobs, top_n)

    # ==================== 测试数据生成 ====================

    def _generate_test_profiles(self, n):
        """生成模拟用户画像（留出法）"""
        cities = ['北京', '上海', '深圳', '杭州', '成都', '武汉', '南京']
        educations = ['本科', '硕士', '博士']
        experiences = ['应届生', '1-3年', '3-5年', '5-10年']
        all_skill_names = [s.name for s in Skill.query.all()]

        profiles = []
        for _ in range(n):
            profile = {
                'expected_city': random.choice(cities),
                'expected_industry': random.choice(['人工智能/机器学习', '大模型/生成式AI', '大数据/数据科学', 'AI基础设施/云原生']),
                'experience': random.choice(experiences),
                'education': random.choice(educations),
                'expected_salary_min': random.randint(10, 30),
                'expected_salary_max': random.randint(35, 70),
                'skills': random.sample(all_skill_names, min(5, len(all_skill_names))) if len(all_skill_names) >= 3 else [],
            }
            profiles.append(profile)
        return profiles

    def _get_ground_truth(self, profile, all_jobs):
        """用独立于推荐算法的客观标准确定 ground truth"""
        relevant = []

        for job in all_jobs:
            score = 0
            # 城市精确匹配 = 30
            if profile.get('expected_city') and job.city == profile['expected_city']:
                score += 30
            # 学历达标 = 25
            edu_order = {'不限': 0, '大专': 1, '本科': 2, '硕士': 3, '博士': 4}
            user_edu = profile.get('education', '')
            job_edu = job.education or '不限'
            user_lvl = edu_order.get(user_edu, 0)
            job_lvl = edu_order.get(job_edu, 0)
            if user_lvl >= job_lvl:
                score += 25
            # 薪资范围内 = 25
            user_min = profile.get('expected_salary_min', 0)
            user_max = profile.get('expected_salary_max', 0)
            if user_min > 0 and user_max > 0:
                job_avg = job.salary_avg or 0
                if user_min <= job_avg <= user_max:
                    score += 25
                elif abs(job_avg - (user_min + user_max) / 2) <= 10:
                    score += 10
            # 经验匹配 = 20
            exp_order = {'应届生': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年以上': 4}
            user_exp = profile.get('experience', '')
            job_exp = job.experience or ''
            user_el = exp_order.get(user_exp, 1)
            job_el = exp_order.get(job_exp, 1)
            if user_el >= job_el:
                score += 20
            elif job_el - user_el == 1:
                score += 10

            if score >= 60:  # 硬阈值：客观认为"相关"
                relevant.append(job.id)

        return relevant


evaluator = RecommendationEvaluator()
