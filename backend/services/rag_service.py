"""
RAG (检索增强生成) 服务
从用户自然语言提问中提取实体 → 查询招聘数据库 → 返回结构化上下文
"""
import time
import re
from models import db
from models.job import Job
from models.skill import Skill
from sqlalchemy import func, or_


class RAGService:
    """招聘数据检索增强服务"""

    @staticmethod
    def search(user_message):
        """
        从用户问题中提取查询意图，检索数据库，返回结构化上下文。

        返回:
        {
            'matched_jobs': [...],      # 匹配的岗位列表（最多20条）
            'stats': {...},             # 聚合统计
            'filters_applied': [...],   # 实际使用的过滤条件
            'total_hits': int,          # 数据库匹配总数
            'db_total': int,            # 数据库岗位总数
            'search_time_ms': int,      # 检索耗时（毫秒）
        }
        """
        t0 = time.time()

        db_total = Job.query.count()
        if db_total == 0:
            return {
                'matched_jobs': [],
                'stats': {},
                'filters_applied': [],
                'total_hits': 0,
                'db_total': 0,
                'search_time_ms': 0,
            }

        # ---- 1. 实体提取 ----
        all_cities = [r[0] for r in db.session.query(Job.city).distinct().all() if r[0]]
        all_titles = [r[0] for r in db.session.query(Job.title).distinct().all() if r[0]]
        all_skills = [s.name for s in Skill.query.all()]

        msg = user_message

        # 提取城市
        cities_found = []
        for c in sorted(all_cities, key=len, reverse=True):  # 长名优先（防 "上海" 吞 "上海市"）
            if c in msg and c not in cities_found:
                cities_found.append(c)

        # 提取岗位名
        titles_found = []
        for t in sorted(all_titles, key=len, reverse=True):
            if t in msg and t not in titles_found:
                titles_found.append(t)

        # 提取技能名
        skills_found = []
        for s in sorted(all_skills, key=len, reverse=True):
            if s.lower() in msg.lower() and s not in skills_found:
                skills_found.append(s)

        # ---- 2. 构建查询 ----
        query = Job.query
        filters_applied = []

        if cities_found:
            query = query.filter(Job.city.in_(cities_found))
            filters_applied.append({'type': 'city', 'values': cities_found})
        if titles_found:
            # 岗位名用 LIKE 模糊匹配（用户可能说 "AI工程师" 而 DB 是 "AI 工程师"）
            title_conditions = [Job.title.like(f'%{t}%') for t in titles_found]
            query = query.filter(or_(*title_conditions))
            filters_applied.append({'type': 'job_title', 'values': titles_found})

        # 如果没有提取到任何实体，做一次关键词全文检索
        if not filters_applied:
            # 提取有意义的词（2字以上中文词 或 英文词）
            keywords = re.findall(r'[一-鿿]{2,}|[a-zA-Z]{2,}', msg)
            if keywords:
                kw_conditions = []
                for kw in keywords[:5]:
                    kw_conditions.append(Job.title.like(f'%{kw}%'))
                    kw_conditions.append(Job.description.like(f'%{kw}%'))
                    kw_conditions.append(Job.requirements.like(f'%{kw}%'))
                query = query.filter(or_(*kw_conditions))
                filters_applied.append({'type': 'keyword', 'values': keywords[:5]})

        # ---- 3. 执行查询 ----
        total_hits = query.count()

        # 取最多 20 条样本
        matched_jobs_raw = query.order_by(Job.salary_avg.desc()).limit(20).all()
        matched_jobs = [j.to_dict() for j in matched_jobs_raw]

        # ---- 4. 聚合统计 ----
        stats = {}
        if matched_jobs_raw:
            salaries = [j.salary_avg for j in matched_jobs_raw if j.salary_avg > 0]
            cities = {}
            titles_counter = {}
            for j in matched_jobs_raw:
                cities[j.city] = cities.get(j.city, 0) + 1
                titles_counter[j.title] = titles_counter.get(j.title, 0) + 1

            stats = {
                'avg_salary': round(sum(salaries) / len(salaries), 1) if salaries else 0,
                'salary_min': min(salaries) if salaries else 0,
                'salary_max': max(salaries) if salaries else 0,
                'city_distribution': sorted(
                    [{'city': c, 'count': n} for c, n in cities.items()],
                    key=lambda x: x['count'], reverse=True
                )[:5],
                'top_titles': sorted(
                    [{'title': t, 'count': n} for t, n in titles_counter.items()],
                    key=lambda x: x['count'], reverse=True
                )[:5],
            }

        search_time_ms = int((time.time() - t0) * 1000)

        return {
            'matched_jobs': matched_jobs,
            'stats': stats,
            'filters_applied': filters_applied,
            'total_hits': total_hits,
            'db_total': db_total,
            'search_time_ms': search_time_ms,
        }

    @staticmethod
    def build_context(search_result):
        """将检索结果格式化为 AI 可读的上下文文本"""
        parts = []

        sr = search_result
        parts.append(f"【以下是从招聘数据库中检索到的真实数据】")
        parts.append(f"数据库岗位总数: {sr['db_total']}")
        parts.append(f"本次检索命中: {sr['total_hits']} 条")
        parts.append(f"检索耗时: {sr['search_time_ms']}ms")

        if sr.get('filters_applied'):
            for f in sr['filters_applied']:
                label_map = {'city': '城市', 'job_title': '岗位', 'keyword': '关键词'}
                label = label_map.get(f['type'], f['type'])
                parts.append(f"检索条件 - {label}: {', '.join(f['values'])}")

        parts.append("")

        if sr.get('stats'):
            s = sr['stats']
            if s.get('avg_salary'):
                parts.append(f"检索结果统计:")
                parts.append(f"- 平均薪资: {s['avg_salary']}K/月")
                if s.get('salary_min') and s.get('salary_max'):
                    parts.append(f"- 薪资范围: {s['salary_min']}K ~ {s['salary_max']}K/月")

            if s.get('city_distribution'):
                city_items = [f"{c['city']}({c['count']})" for c in s['city_distribution']]
                parts.append(f"- 城市分布: {', '.join(city_items)}")

            if s.get('top_titles'):
                title_items = [f"{t['title']}({t['count']})" for t in s['top_titles']]
                parts.append(f"- 热门岗位: {', '.join(title_items)}")

            parts.append("")

        if sr.get('matched_jobs'):
            parts.append(f"匹配岗位样本 (共展示 {min(len(sr['matched_jobs']), 20)} 条):")
            for i, job in enumerate(sr['matched_jobs'][:20]):
                skills_str = ', '.join(job.get('skills', [])[:5])
                parts.append(
                    f"  [{i+1}] {job['title']} | {job['company']} | {job['city']} | "
                    f"{job['salary_min']}-{job['salary_max']}K | {job['experience']} | "
                    f"{job['education']} | 技能: {skills_str}"
                )

        parts.append("")
        parts.append("【请基于以上真实数据库检索结果回答用户问题。如果数据不足以回答，请如实说明，并结合你的知识提供补充建议。务必在回答中引用具体的薪资数字、城市、岗位名等数据。】")

        return '\n'.join(parts)
