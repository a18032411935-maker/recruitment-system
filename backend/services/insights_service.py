"""
研究洞察服务
自动从招聘数据库提取高层次研究发现，供前端"研究发现"页面展示。
每个发现包含标题、图标、数据、结论文本。
"""
from collections import defaultdict
from models import db
from models.job import Job
from models.skill import Skill
from sqlalchemy import func, desc


class InsightsService:
    """自动生成招聘市场研究发现"""

    @staticmethod
    def generate():
        """生成所有研究发现"""

        total_jobs = Job.query.count()
        if total_jobs < 10:
            return {'insights': [], 'summary': '数据不足，请先生成招聘数据'}

        findings = []

        # ---- 发现 1: 岗位城市集中度 ----
        findings.append(InsightsService._city_concentration())

        # ---- 发现 2: 学历要求格局 ----
        findings.append(InsightsService._education_landscape())

        # ---- 发现 3: 技能需求 Top 10 ----
        findings.append(InsightsService._skill_demand())

        # ---- 发现 4: 薪资最高行业 ----
        findings.append(InsightsService._top_salary_industries())

        # ---- 发现 5: 经验与薪资关系 ----
        findings.append(InsightsService._experience_salary())

        # ---- 发现 6: 最紧缺岗位 ----
        findings.append(InsightsService._most_demanded_jobs())

        # ---- 发现 7: 城市薪资溢价 ----
        findings.append(InsightsService._city_salary_premium())

        # ---- 发现 8: 技能组合价值 ----
        findings.append(InsightsService._skill_clusters())

        summary = (
            f"基于 {total_jobs} 条招聘数据，"
            f"覆盖 {db.session.query(func.count(func.distinct(Job.city))).scalar() or 0} 个城市、"
            f"{db.session.query(func.count(func.distinct(Job.company))).scalar() or 0} 家企业，"
            f"生成 {len(findings)} 项研究发现。"
        )

        return {
            'insights': [f for f in findings if f is not None],
            'summary': summary,
            'total_jobs': total_jobs,
        }

    @staticmethod
    def _city_concentration():
        """发现：一线城市岗位集中度"""
        # Top 城市统计
        city_stats = db.session.query(
            Job.city, func.count(Job.id)
        ).group_by(Job.city).order_by(desc(func.count(Job.id))).limit(10).all()

        total = sum(c for _, c in city_stats)
        top3 = city_stats[:3]
        top3_pct = round(sum(c for _, c in top3) / total * 100, 1) if total else 0

        # AI/技术类岗位城市分布
        ai_terms = ['AI', '人工智能', '算法', '机器学习', '深度学习', '自然语言', '计算机视觉']
        ai_city = defaultdict(int)
        ai_jobs = Job.query.filter(
            Job.title.contains('AI') | Job.title.contains('算法') |
            Job.title.contains('机器学习') | Job.title.contains('人工智能') |
            Job.title.contains('自然语言')
        ).all()
        for j in ai_jobs:
            ai_city[j.city] += 1

        return {
            'id': 'city_concentration',
            'icon': '📍',
            'title': '岗位高度集中于一线城市',
            'tag': '城市分布',
            'tag_color': 'blue',
            'level': 'high',
            'data': {
                'cities': [{'name': c, 'count': n, 'pct': round(n / total * 100, 1)} for c, n in city_stats],
                'top3_pct': top3_pct,
                'total': total,
            },
            'conclusion': (
                f"**{top3_pct}%** 的岗位集中在 **{top3[0][0]}、{top3[1][0]}、{top3[2][0]}** 三大城市。"
                f"其中 **{top3[0][0]}** 以 {top3[0][1]} 个岗位领跑全国。"
            ),
            'suggestion': (
                '求职者应优先考虑一线城市，同时关注新兴城市（杭州、成都、武汉）的机会——'
                '这些城市岗位增速快、生活成本较低，是性价比更高的选择。'
            ),
        }

    @staticmethod
    def _education_landscape():
        """发现：学历要求格局"""
        edu_stats = db.session.query(
            Job.education, func.count(Job.id)
        ).group_by(Job.education).order_by(desc(func.count(Job.id))).all()

        total = sum(c for _, c in edu_stats if c)

        # 本科及以上占比
        bachelor_plus = sum(c for e, c in edu_stats if e in ('本科', '硕士', '博士') and c)

        # 按学历统计薪资
        edu_salary = db.session.query(
            Job.education, func.avg(Job.salary_avg)
        ).filter(Job.salary_avg > 0).group_by(Job.education).all()
        edu_salary_map = {e: round(float(s), 1) for e, s in edu_salary if s}

        return {
            'id': 'education_landscape',
            'icon': '🎓',
            'title': '本科是门槛，硕博获薪资溢价',
            'tag': '学历分析',
            'tag_color': 'purple',
            'level': 'high',
            'data': {
                'distribution': [
                    {'name': e if e else '未知', 'count': c, 'pct': round(c / total * 100, 1)}
                    for e, c in edu_stats if c
                ],
                'salary_by_edu': [
                    {'name': e, 'avg_salary': edu_salary_map.get(e, 0)}
                    for e, _ in edu_stats if e in edu_salary_map
                ],
            },
            'conclusion': (
                f"**本科及以上**学历要求覆盖 **{round(bachelor_plus / total * 100, 1) if total else 0}%** 的岗位。"
                + (f"硕士平均薪资（{edu_salary_map.get('硕士', 0)}K）比本科（{edu_salary_map.get('本科', 0)}K）高出 "
                   f"约 {round((edu_salary_map.get('硕士', 0) / edu_salary_map.get('本科', 1) - 1) * 100) if edu_salary_map.get('本科', 0) > 0 else '—'}%。" if '硕士' in edu_salary_map and '本科' in edu_salary_map else '')
            ),
            'suggestion': (
                '对于高薪资岗位（如 AI、架构师），硕士学历是重要加分项；'
                '但多数开发岗以本科为主流，经验比学历更关键。'
            ),
        }

    @staticmethod
    def _skill_demand():
        """发现：技能需求 Top 10"""
        top_skills = Skill.query.order_by(Skill.frequency.desc()).limit(15).all()

        if not top_skills:
            return None

        total_freq = sum(s.frequency for s in top_skills)

        # 技能薪资
        skill_salary = []
        for s in top_skills[:10]:
            # 查找该技能出现的岗位的平均薪资
            avg_sal = db.session.query(func.avg(Job.salary_avg)).join(
                Job.skills
            ).filter(Skill.id == s.id, Job.salary_avg > 0).scalar()
            skill_salary.append({
                'name': s.name,
                'frequency': s.frequency,
                'avg_salary': round(float(avg_sal), 1) if avg_sal else 0,
            })

        return {
            'id': 'skill_demand',
            'icon': '🔥',
            'title': '技术栈需求高度集中于主流技术',
            'tag': '技能分析',
            'tag_color': 'orange',
            'level': 'high',
            'data': {
                'skills': skill_salary,
                'total_frequency': total_freq,
            },
            'conclusion': (
                f"**{top_skills[0].name}** 以 **{top_skills[0].frequency}** 次需求位居榜首，"
                f"远超第二名 **{top_skills[1].name}**（{top_skills[1].frequency}次）。"
                f"前 5 项技能合计占总需求的 **{round(sum(s.frequency for s in top_skills[:5]) / total_freq * 100, 1)}%**。"
            ),
            'suggestion': (
                f'入门阶段应优先掌握 **{top_skills[0].name}** 和 **{top_skills[1].name if len(top_skills) > 1 else ""}**；'
                f'进阶阶段需补齐 **{top_skills[-1].name if len(top_skills) > 5 else ""}** 等差异化技能以形成竞争力。'
            ),
        }

    @staticmethod
    def _top_salary_industries():
        """发现：薪资最高行业"""
        ind_salary = db.session.query(
            Job.industry,
            func.count(Job.id),
            func.avg(Job.salary_avg),
            func.max(Job.salary_avg),
        ).filter(Job.salary_avg > 0, Job.industry != '').group_by(
            Job.industry
        ).having(func.count(Job.id) >= 5).order_by(
            desc(func.avg(Job.salary_avg))
        ).limit(8).all()

        if not ind_salary:
            return None

        all_avg = db.session.query(func.avg(Job.salary_avg)).filter(Job.salary_avg > 0).scalar() or 1

        return {
            'id': 'top_salary_industries',
            'icon': '💰',
            'title': 'AI与金融科技领跑薪资榜单',
            'tag': '薪资排行',
            'tag_color': 'green',
            'level': 'high',
            'data': {
                'industries': [
                    {
                        'name': name,
                        'job_count': cnt,
                        'avg_salary': round(float(avg_s), 1),
                        'max_salary': round(float(max_s), 1),
                        'premium_pct': round((float(avg_s) / float(all_avg) - 1) * 100, 1),
                    }
                    for name, cnt, avg_s, max_s in ind_salary
                ],
                'overall_avg': round(float(all_avg), 1),
            },
            'conclusion': (
                f"**{ind_salary[0][0]}** 行业以均薪 **{round(float(ind_salary[0][2]), 1)}K** 位居第一，"
                f"比全行业均薪（{round(float(all_avg), 1)}K）高出 **{round((float(ind_salary[0][2]) / float(all_avg) - 1) * 100, 1)}%**。"
            ),
            'suggestion': (
                f'追求高薪的求职者应优先考虑 **{ind_salary[0][0]}** 和 **{ind_salary[1][0] if len(ind_salary) > 1 else ""}** 行业。'
                '但也要注意这些行业对技能和学历要求更高，入行门槛相应提升。'
            ),
        }

    @staticmethod
    def _experience_salary():
        """发现：经验与薪资增长关系"""
        exp_salary = db.session.query(
            Job.experience,
            func.count(Job.id),
            func.avg(Job.salary_avg),
        ).filter(Job.salary_avg > 0, Job.experience != '').group_by(
            Job.experience
        ).order_by(
            func.avg(Job.salary_avg)
        ).all()

        if len(exp_salary) < 2:
            return None

        # 计算薪资增速
        prev_sal = None
        growth_rates = []
        for exp, cnt, avg_s in exp_salary:
            if prev_sal and prev_sal > 0:
                growth = round((float(avg_s) / prev_sal - 1) * 100, 1)
                growth_rates.append({'from': prev_exp, 'to': exp, 'growth_pct': growth, 'avg_salary': round(float(avg_s), 1)})
            prev_exp, prev_sal = exp, float(avg_s)

        max_growth = max(growth_rates, key=lambda g: g['growth_pct']) if growth_rates else None

        return {
            'id': 'experience_salary',
            'icon': '📈',
            'title': '经验每提升一档，薪资跳跃式增长',
            'tag': '薪资增长',
            'tag_color': 'cyan',
            'level': 'medium',
            'data': {
                'levels': [
                    {'name': exp, 'count': cnt, 'avg_salary': round(float(avg_s), 1)}
                    for exp, cnt, avg_s in exp_salary
                ],
                'growth_rates': growth_rates,
            },
            'conclusion': (
                (f"从 **{max_growth['from']}** 到 **{max_growth['to']}** 的薪资涨幅最大，"
                 f"达 **{max_growth['growth_pct']}%**。") if max_growth else ''
            ),
            'suggestion': (
                '工作前 5 年是薪资增长的黄金期，建议在这段时间内持续跳槽或晋升，'
                '每次跳槽争取 20%-30% 的薪资增幅。'
            ),
        }

    @staticmethod
    def _most_demanded_jobs():
        """发现：最紧缺岗位"""
        hot_titles = db.session.query(
            Job.title, func.count(Job.id), func.avg(Job.salary_avg)
        ).filter(Job.salary_avg > 0).group_by(
            Job.title
        ).having(func.count(Job.id) >= 3).order_by(
            desc(func.count(Job.id))
        ).limit(12).all()

        if not hot_titles:
            return None

        # 增长趋势：按城市数量判断需求广度
        title_coverage = []
        for title, cnt, avg_s in hot_titles[:8]:
            city_cnt = db.session.query(
                func.count(func.distinct(Job.city))
            ).filter(Job.title == title).scalar()
            title_coverage.append({
                'title': title,
                'job_count': cnt,
                'avg_salary': round(float(avg_s), 1),
                'city_count': city_cnt,
            })

        return {
            'id': 'most_demanded_jobs',
            'icon': '🎯',
            'title': '技术研发类岗位需求最旺盛',
            'tag': '岗位热度',
            'tag_color': 'red',
            'level': 'high',
            'data': {
                'jobs': title_coverage,
            },
            'conclusion': (
                f"**{title_coverage[0]['title']}** 以 **{title_coverage[0]['job_count']}** 个岗位领跑需求榜，"
                f"覆盖 **{title_coverage[0]['city_count']}** 个城市，说明全国范围都在抢这类人才。"
            ),
            'suggestion': (
                f'如果你还在选择学习方向，**{title_coverage[0]["title"]}** 和 '
                f'**{title_coverage[1]["title"] if len(title_coverage) > 1 else ""}** '
                f'是就业面最广、容错率最高的选择。'
            ),
        }

    @staticmethod
    def _city_salary_premium():
        """发现：城市薪资溢价"""
        city_salary = db.session.query(
            Job.city,
            func.count(Job.id),
            func.avg(Job.salary_avg),
        ).filter(Job.salary_avg > 0).group_by(
            Job.city
        ).having(func.count(Job.id) >= 10).order_by(
            desc(func.avg(Job.salary_avg))
        ).limit(8).all()

        if not city_salary:
            return None

        all_avg = db.session.query(func.avg(Job.salary_avg)).filter(Job.salary_avg > 0).scalar() or 1

        # 生活成本估计系数（相对值）
        cost_index = {
            '北京': 1.0, '上海': 0.95, '深圳': 0.95, '广州': 0.65,
            '杭州': 0.65, '成都': 0.35, '武汉': 0.30, '南京': 0.55,
            '西安': 0.25, '长沙': 0.25, '苏州': 0.50, '重庆': 0.30,
        }

        cities = []
        for city, cnt, avg_s in city_salary:
            salary = round(float(avg_s), 1)
            cost = cost_index.get(city, 0.5)
            # 薪资购买力 = 薪资 / 生活成本系数
            purchasing_power = round(salary / cost, 1) if cost > 0 else salary
            cities.append({
                'city': city,
                'job_count': cnt,
                'avg_salary': salary,
                'premium_pct': round((salary / float(all_avg) - 1) * 100, 1),
                'cost_index': cost,
                'purchasing_power': purchasing_power,
            })

        # 按购买力重排
        cities_by_pp = sorted(cities, key=lambda x: x['purchasing_power'], reverse=True)

        return {
            'id': 'city_salary_premium',
            'icon': '🏙️',
            'title': '高薪城市 ≠ 高购买力城市',
            'tag': '城市对比',
            'tag_color': 'magenta',
            'level': 'medium',
            'data': {
                'cities': cities,
                'top_purchasing_power': cities_by_pp[:3],
                'overall_avg_salary': round(float(all_avg), 1),
            },
            'conclusion': (
                f"**{city_salary[0][0]}** 名义薪资最高（{round(float(city_salary[0][2]), 1)}K），"
                f"但考虑到生活成本，**{cities_by_pp[0]['city']}** 的实际购买力最强"
                f"（购买力指数 {cities_by_pp[0]['purchasing_power']}）。"
            ),
            'suggestion': (
                '求职时不要只看名义薪资——广州、成都、长沙等城市虽然薪资低，但生活成本更低，'
                '实际可支配收入可能超过一线城市。'
            ),
        }

    @staticmethod
    def _skill_clusters():
        """发现：技能组合关系"""
        top_skill_names = [s.name for s in Skill.query.order_by(
            Skill.frequency.desc()
        ).limit(15).all()]

        if len(top_skill_names) < 5:
            return None

        # 分析技能共现关系
        cooccurrence = defaultdict(lambda: defaultdict(int))
        all_jobs = Job.query.limit(500).all()

        for job in all_jobs:
            job_skills = [s.name for s in job.skills.all()]
            for i, s1 in enumerate(job_skills):
                if s1 not in top_skill_names:
                    continue
                for s2 in job_skills[i + 1:]:
                    if s2 not in top_skill_names:
                        continue
                    cooccurrence[s1][s2] += 1
                    cooccurrence[s2][s1] += 1

        # 找最强关联对
        pairs = []
        seen = set()
        for s1, related in cooccurrence.items():
            for s2, cnt in sorted(related.items(), key=lambda x: x[1], reverse=True):
                pair_key = tuple(sorted([s1, s2]))
                if pair_key not in seen:
                    seen.add(pair_key)
                    pairs.append({'skill_a': pair_key[0], 'skill_b': pair_key[1], 'count': cnt})

        pairs.sort(key=lambda x: x['count'], reverse=True)
        top_pairs = pairs[:6]

        # 按岗位类型推荐技能组合
        clusters = [
            {
                'name': '数据科学',
                'skills': ['Python', 'SQL', 'Pandas', 'PyTorch', 'TensorFlow', 'Spark'],
            },
            {
                'name': '后端开发',
                'skills': ['Java', 'MySQL', 'Redis', 'Docker', 'Kubernetes', 'Spring'],
            },
            {
                'name': '前端开发',
                'skills': ['JavaScript', 'TypeScript', 'React', 'Vue.js', 'Node.js'],
            },
            {
                'name': '云计算/运维',
                'skills': ['Linux', 'Docker', 'Kubernetes', 'AWS', 'Python'],
            },
        ]

        # 过滤：只保留数据库中有的技能
        valid_clusters = []
        for cluster in clusters:
            valid_skills = [s for s in cluster['skills'] if s in top_skill_names]
            if len(valid_skills) >= 3:
                valid_clusters.append({**cluster, 'skills': valid_skills})

        if not top_pairs and not valid_clusters:
            return None

        return {
            'id': 'skill_clusters',
            'icon': '🧩',
            'title': '技能之间存在强关联效应',
            'tag': '技能组合',
            'tag_color': 'geekblue',
            'level': 'medium',
            'data': {
                'top_pairs': top_pairs,
                'clusters': valid_clusters,
            },
            'conclusion': (
                (f"**{top_pairs[0]['skill_a']}** 和 **{top_pairs[0]['skill_b']}** 是共现最频繁的技能组合"
                 f"（共同出现 {top_pairs[0]['count']} 次），掌握了其中一项就必须学习另一项。") if top_pairs else ''
            ),
            'suggestion': (
                '学习技能时建议按"组合"学——单学一项技能的竞争力远不如学会一个技能组合。'
                '例如：学 Python 必须同步掌握 SQL 和 Pandas，才能胜任数据分析工作。'
            ),
        }
