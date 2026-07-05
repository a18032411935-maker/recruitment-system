"""
统计检验服务
实现 t-test, ANOVA, 效应量 (Cohen's d), 相关性分析
"""
import math
from collections import defaultdict
from models import db
from models.job import Job
from sqlalchemy import func


class StatisticalTests:
    """招聘数据统计检验"""

    @staticmethod
    def run_all_tests():
        """运行所有统计检验"""
        results = {}

        # 检验 1: 一线 vs 新一线城市 AI 薪资差异
        results['city_salary_ttest'] = StatisticalTests.city_salary_ttest()

        # 检验 2: 不同学历薪资 ANOVA
        results['education_anova'] = StatisticalTests.education_salary_anova()

        # 检验 3: 经验与薪资 Pearson 相关
        results['experience_correlation'] = StatisticalTests.experience_salary_correlation()

        # 检验 4: 大模型岗 vs 传统算法岗薪资差异
        results['llm_vs_ml'] = StatisticalTests.llm_vs_ml_ttest()

        # 检验 5: 行业薪资 ANOVA
        results['industry_anova'] = StatisticalTests.industry_salary_anova()

        return results

    @staticmethod
    def city_salary_ttest():
        """独立样本 t 检验: 一线城市 vs 新一线城市 AI 岗位薪资"""
        tier1 = ['北京', '上海', '深圳']
        tier2 = ['杭州', '成都', '武汉', '南京', '西安', '长沙', '苏州', '合肥']

        salaries_t1 = [j.salary_avg for j in Job.query.filter(
            Job.city.in_(tier1), Job.salary_avg > 0
        ).all()]

        salaries_t2 = [j.salary_avg for j in Job.query.filter(
            Job.city.in_(tier2), Job.salary_avg > 0
        ).all()]

        if len(salaries_t1) < 5 or len(salaries_t2) < 5:
            return {'error': '样本量不足'}

        mean1 = _mean(salaries_t1)
        mean2 = _mean(salaries_t2)
        std1_pooled = _pooled_std(salaries_t1, salaries_t2)

        # Welch's t-test
        t_stat, p_value, df = _welch_ttest(salaries_t1, salaries_t2)

        # Cohen's d (效应量)
        d = abs(mean1 - mean2) / std1_pooled if std1_pooled > 0 else 0

        return {
            'test': 'Welch 独立样本 t 检验',
            'hypothesis': {
                'H0': '一线城市与新一线城市 AI 岗位薪资无显著差异',
                'H1': '一线城市与新一线城市 AI 岗位薪资存在显著差异',
            },
            'groups': {
                'tier1': {'label': f'一线城市 ({", ".join(tier1)})', 'n': len(salaries_t1), 'mean': round(mean1, 2), 'std': round(_std(salaries_t1), 2)},
                'tier2': {'label': f'新一线城市 ({", ".join(tier2[:4])}...)', 'n': len(salaries_t2), 'mean': round(mean2, 2), 'std': round(_std(salaries_t2), 2)},
            },
            'statistics': {
                't_statistic': round(t_stat, 4),
                'p_value': f'{p_value:.6f}',
                'degrees_of_freedom': round(df, 1),
                'cohens_d': round(d, 3),
                'effect_size': _effect_size_label(d),
            },
            'significant': p_value < 0.05,
            'alpha': 0.05,
            'conclusion': (
                f"一线城市 AI 岗位均薪 {round(mean1, 1)}K，"
                f"新一线城市均薪 {round(mean2, 1)}K。"
                f"t({round(df, 1)}) = {round(t_stat, 3)}, p = {p_value:.4f}。"
                f"{'拒绝 H0：两者薪资差异统计显著。' if p_value < 0.05 else '无法拒绝 H0：差异未达统计显著水平。'}"
                f" 效应量 Cohen's d = {round(d, 3)}（{_effect_size_label(d)}）。"
            ),
        }

    @staticmethod
    def education_salary_anova():
        """单因素 ANOVA: 不同学历层次的薪资差异"""
        edu_levels = ['大专', '本科', '硕士', '博士']
        groups = {}
        for edu in edu_levels:
            salaries = [j.salary_avg for j in Job.query.filter(
                Job.education == edu, Job.salary_avg > 0
            ).all()]
            if len(salaries) >= 3:
                groups[edu] = salaries

        if len(groups) < 3:
            return {'error': '样本组数不足'}

        f_stat, p_value = _oneway_anova(list(groups.values()))

        # 组间统计
        group_stats = []
        for edu, salaries in groups.items():
            group_stats.append({
                'level': edu,
                'n': len(salaries),
                'mean': round(_mean(salaries), 2),
                'std': round(_std(salaries), 2),
            })

        # 两两比较（Tukey HSD 简化）
        pairwise = []
        edu_names = list(groups.keys())
        for i in range(len(edu_names)):
            for j in range(i + 1, len(edu_names)):
                e1, e2 = edu_names[i], edu_names[j]
                t, p, _ = _welch_ttest(groups[e1], groups[e2])
                pairwise.append({
                    'pair': f'{e1} vs {e2}',
                    'mean_diff': round(_mean(groups[e1]) - _mean(groups[e2]), 2),
                    'p_value': f'{p:.4f}',
                    'significant': p < 0.05,
                })

        return {
            'test': '单因素 ANOVA（Welch 修正）',
            'hypothesis': {
                'H0': '各学历层次的 AI 岗位薪资无显著差异',
                'H1': '至少有一个学历层次的薪资与其他层次存在显著差异',
            },
            'groups': group_stats,
            'pairwise': pairwise,
            'statistics': {
                'f_statistic': round(f_stat, 4),
                'p_value': f'{p_value:.6f}',
            },
            'significant': p_value < 0.05,
            'alpha': 0.05,
            'conclusion': (
                f"F = {round(f_stat, 3)}, p = {p_value:.4f}。"
                f"{'拒绝 H0：不同学历层次的薪资存在统计显著差异。' if p_value < 0.05 else '无法拒绝 H0：不同学历层次薪资差异不显著。'}"
            ),
        }

    @staticmethod
    def experience_salary_correlation():
        """Pearson 相关系数: 经验年限与薪资"""
        exp_order = {'不限': 0, '应届生': 1, '1-3年': 2, '3-5年': 3, '5-10年': 4, '10年以上': 5}

        pairs = []
        for job in Job.query.filter(Job.salary_avg > 0, Job.experience != '').all():
            lvl = exp_order.get(job.experience, 1)
            pairs.append((lvl, job.salary_avg))

        if len(pairs) < 10:
            return {'error': '样本量不足'}

        x = [p[0] for p in pairs]
        y = [p[1] for p in pairs]
        r = _pearson_r(x, y)

        # Spearman 秩相关（更稳健）
        spearman_r = _spearman_r(x, y)

        # t 检验: H0: ρ = 0
        n = len(pairs)
        t_stat = r * math.sqrt((n - 2) / (1 - r * r)) if abs(r) < 1 else float('inf')
        df = n - 2
        p_value = _t_to_p(t_stat, df) if df > 0 else 0

        # 分组统计
        by_exp = defaultdict(list)
        for lvl, sal in pairs:
            by_exp[lvl].append(sal)

        group_stats = []
        for lvl in sorted(by_exp.keys()):
            rev = {v: k for k, v in exp_order.items()}
            group_stats.append({
                'level': rev.get(lvl, str(lvl)),
                'n': len(by_exp[lvl]),
                'mean': round(_mean(by_exp[lvl]), 2),
                'std': round(_std(by_exp[lvl]), 2),
            })

        return {
            'test': 'Pearson 积矩相关系数 + Spearman 秩相关',
            'hypothesis': {
                'H0': '经验等级与薪资不存在线性相关（ρ = 0）',
                'H1': '经验等级与薪资存在显著正相关（ρ > 0）',
            },
            'by_experience_level': group_stats,
            'statistics': {
                'pearson_r': round(r, 4),
                'spearman_rho': round(spearman_r, 4),
                't_statistic': round(t_stat, 4),
                'p_value': f'{p_value:.6f}',
                'n': n,
            },
            'significant': p_value < 0.05,
            'alpha': 0.05,
            'conclusion': (
                f"Pearson r = {round(r, 3)}（{_correlation_label(r)}）, "
                f"Spearman ρ = {round(spearman_r, 3)}。"
                f"t({df}) = {round(t_stat, 3)}, p = {p_value:.4f}。"
                f"{'拒绝 H0：经验与薪资存在统计显著的正相关。' if p_value < 0.05 else '无法拒绝 H0。'}"
            ),
        }

    @staticmethod
    def llm_vs_ml_ttest():
        """独立样本 t 检验: 大模型岗 vs 传统 ML 岗薪资"""
        llm_keywords = ['大模型', 'LLM', 'Prompt', 'Agent', 'RAG', 'GPT', 'LLaMA']
        ml_keywords = ['机器学习', '深度学习', '推荐算法', '计算机视觉', 'NLP', '数据科学']

        llm_salaries = []
        ml_salaries = []

        for job in Job.query.filter(Job.salary_avg > 0).all():
            title = job.title or ''
            if any(kw in title for kw in llm_keywords):
                llm_salaries.append(job.salary_avg)
            elif any(kw in title for kw in ml_keywords):
                ml_salaries.append(job.salary_avg)

        if len(llm_salaries) < 5 or len(ml_salaries) < 5:
            return {'error': '样本量不足'}

        mean_llm = _mean(llm_salaries)
        mean_ml = _mean(ml_salaries)
        t_stat, p_value, df = _welch_ttest(llm_salaries, ml_salaries)

        pooled_std = _pooled_std(llm_salaries, ml_salaries)
        d = abs(mean_llm - mean_ml) / pooled_std if pooled_std > 0 else 0

        return {
            'test': 'Welch 独立样本 t 检验',
            'hypothesis': {
                'H0': '大模型岗位与传统 ML 岗位薪资无显著差异',
                'H1': '大模型岗位薪资显著高于传统 ML 岗位',
            },
            'groups': {
                'llm': {'label': '大模型岗', 'n': len(llm_salaries), 'mean': round(mean_llm, 2), 'std': round(_std(llm_salaries), 2)},
                'ml': {'label': '传统 ML 岗', 'n': len(ml_salaries), 'mean': round(mean_ml, 2), 'std': round(_std(ml_salaries), 2)},
            },
            'statistics': {
                't_statistic': round(t_stat, 4),
                'p_value': f'{p_value:.6f}',
                'degrees_of_freedom': round(df, 1),
                'cohens_d': round(d, 3),
                'effect_size': _effect_size_label(d),
            },
            'significant': p_value < 0.05,
            'alpha': 0.05,
            'conclusion': (
                f"大模型岗均薪 {round(mean_llm, 1)}K vs 传统 ML 岗 {round(mean_ml, 1)}K。"
                f"t({round(df, 1)}) = {round(t_stat, 3)}, p = {p_value:.4f}。"
                f"{'拒绝 H0：差异统计显著。' if p_value < 0.05 else '无法拒绝 H0。'}"
                f" 效应量 d = {round(d, 3)}（{_effect_size_label(d)}）。"
            ),
        }

    @staticmethod
    def industry_salary_anova():
        """单因素 ANOVA: 不同行业薪资差异"""
        industries = db.session.query(Job.industry).filter(Job.industry != '').distinct().all()
        groups = {}
        for (ind,) in industries:
            salaries = [j.salary_avg for j in Job.query.filter(
                Job.industry == ind, Job.salary_avg > 0
            ).all()]
            if len(salaries) >= 5:
                groups[ind] = salaries

        if len(groups) < 3:
            return {'error': '样本组数不足'}

        f_stat, p_value = _oneway_anova(list(groups.values()))

        group_stats = []
        for ind, salaries in sorted(groups.items(), key=lambda x: -_mean(x[1])):
            group_stats.append({
                'industry': ind,
                'n': len(salaries),
                'mean': round(_mean(salaries), 2),
                'std': round(_std(salaries), 2),
            })

        return {
            'test': '单因素 ANOVA',
            'hypothesis': {
                'H0': '各行业 AI/数据岗位薪资无显著差异',
                'H1': '至少有一个行业的薪资与其他行业存在显著差异',
            },
            'groups': group_stats,
            'statistics': {
                'f_statistic': round(f_stat, 4),
                'p_value': f'{p_value:.6f}',
            },
            'significant': p_value < 0.05,
            'alpha': 0.05,
            'conclusion': (
                f"F = {round(f_stat, 3)}, p = {p_value:.4f}。"
                f"{'拒绝 H0：不同行业的薪资存在统计显著差异。' if p_value < 0.05 else '无法拒绝 H0。'}"
            ),
        }


# ==================== 纯 Python 统计函数 ====================

def _mean(lst):
    return sum(lst) / len(lst) if lst else 0

def _std(lst):
    m = _mean(lst)
    n = len(lst)
    if n < 2:
        return 0
    return math.sqrt(sum((x - m) ** 2 for x in lst) / (n - 1))

def _pooled_std(a, b):
    n1, n2 = len(a), len(b)
    s1, s2 = _std(a), _std(b)
    return math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))

def _welch_ttest(a, b):
    """Welch's t-test (不假设方差相等)"""
    m1, m2 = _mean(a), _mean(b)
    s1, s2 = _std(a), _std(b)
    n1, n2 = len(a), len(b)

    if s1 == 0 and s2 == 0:
        return 0.0, 1.0, n1 + n2 - 2

    se = math.sqrt(s1**2 / n1 + s2**2 / n2)
    if se == 0:
        return 0.0, 1.0, n1 + n2 - 2

    t = (m1 - m2) / se
    # Welch-Satterthwaite df
    num = (s1**2 / n1 + s2**2 / n2) ** 2
    denom = (s1**2 / n1)**2 / (n1 - 1) + (s2**2 / n2)**2 / (n2 - 1)
    df = num / denom if denom > 0 else n1 + n2 - 2

    p = _t_to_p(abs(t), df) * 2  # two-tailed
    return t, p, df

def _oneway_anova(groups):
    """Welch ANOVA"""
    k = len(groups)
    all_vals = [v for g in groups for v in g]
    grand_mean = _mean(all_vals)

    # SSB
    ssb = sum(len(g) * (_mean(g) - grand_mean) ** 2 for g in groups)
    # SSW
    ssw = sum(sum((v - _mean(g)) ** 2 for v in g) for g in groups)

    dfb = k - 1
    dfw = sum(len(g) - 1 for g in groups)

    if dfw == 0 or ssw == 0:
        return 0.0, 1.0

    msb = ssb / dfb
    msw = ssw / dfw
    f = msb / msw

    # F distribution approximation
    p = _f_to_p(f, dfb, dfw)
    return f, p

def _pearson_r(x, y):
    n = len(x)
    mx, my = _mean(x), _mean(y)
    sx, sy = _std(x), _std(y)
    if sx == 0 or sy == 0:
        return 0
    return sum((x[i] - mx) * (y[i] - my) for i in range(n)) / ((n - 1) * sx * sy)

def _spearman_r(x, y):
    """Spearman rank correlation"""
    n = len(x)
    def rank(lst):
        sorted_with_idx = sorted(enumerate(lst), key=lambda v: v[1])
        ranks = [0] * n
        i = 0
        while i < n:
            j = i
            while j < n and sorted_with_idx[j][1] == sorted_with_idx[i][1]:
                j += 1
            avg_rank = (i + j + 1) / 2.0
            for k in range(i, j):
                ranks[sorted_with_idx[k][0]] = avg_rank
            i = j
        return ranks

    rx = rank(x)
    ry = rank(y)
    d2 = sum((rx[i] - ry[i]) ** 2 for i in range(n))
    return 1 - (6 * d2) / (n * (n**2 - 1))

def _t_to_p(t, df):
    """Approximate two-tailed p-value from t-distribution (Abramowitz & Stegun 26.7.1)"""
    if df <= 0:
        return 1.0
    # Use a simple approximation
    x = df / (df + t * t)
    # Incomplete beta function approximation
    p = 1 - _incomplete_beta(df / 2, 0.5, x) / 2
    return max(0.0, min(1.0, p))

def _f_to_p(f, df1, df2):
    """Approximate p-value from F-distribution"""
    if f <= 0:
        return 1.0
    x = df2 / (df2 + df1 * f)
    p = 1 - _incomplete_beta(df2 / 2, df1 / 2, x)
    return max(0.0, min(1.0, p))

def _incomplete_beta(a, b, x):
    """Regularized incomplete beta function (continued fraction)"""
    if x == 0:
        return 0.0
    if x == 1:
        return 1.0

    # Continued fraction for I_x(a,b)
    # Using the Lentz algorithm for numerical stability
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))

    f = 1.0
    c = 1.0
    d = 1.0 - (a + b) * x / (a + 1)
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d

    for m in range(1, 200):
        m2 = 2 * m
        # odd term
        d = 1.0 + m * (b - m) * x / ((a + m2 - 1) * (a + m2))
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + m * (a - m) * x / ((a + m2) * (a + m2 + 1))
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / (c * d)
        # even term
        c = 1.0 + m * (b - m) * x / ((a + m2) * (a + m2 + 1))
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / (c * d + 1.0)
        f *= d
        h *= f
        if abs(f - 1.0) < 1e-7:
            break

    return front * (h - 1.0) / a


def _effect_size_label(d):
    if d < 0.2:
        return '可忽略'
    if d < 0.5:
        return '小'
    if d < 0.8:
        return '中等'
    return '大'

def _correlation_label(r):
    r_abs = abs(r)
    if r_abs < 0.1:
        return '可忽略'
    if r_abs < 0.3:
        return '弱'
    if r_abs < 0.5:
        return '中等'
    if r_abs < 0.7:
        return '强'
    return '非常强'
