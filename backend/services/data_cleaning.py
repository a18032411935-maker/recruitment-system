"""
数据清洗服务
"""
from utils.text_processor import normalize_city, normalize_experience, normalize_education


def clean_job_data(job_dict):
    """清洗单条岗位数据"""
    if not job_dict:
        return None

    # 1. 城市名称标准化
    job_dict['city'] = normalize_city(job_dict.get('city', ''))

    # 2. 经验要求标准化
    job_dict['experience'] = normalize_experience(job_dict.get('experience', ''))

    # 3. 学历要求标准化
    job_dict['education'] = normalize_education(job_dict.get('education', ''))

    # 4. 薪资标准化 - 确保是整数
    salary_min = job_dict.get('salary_min', 0)
    salary_max = job_dict.get('salary_max', 0)

    if isinstance(salary_min, str):
        salary_min = extract_salary_number(salary_min)
    if isinstance(salary_max, str):
        salary_max = extract_salary_number(salary_max)

    # 薪资合理性检查
    if salary_min <= 0 and salary_max <= 0:
        salary_min, salary_max = 5, 15  # 默认值

    if salary_min > salary_max:
        salary_min, salary_max = salary_max, salary_min

    # 过高薪资可能是年薪，转换为月薪(K)
    if salary_max > 200:
        salary_min = int(salary_min / 12)
        salary_max = int(salary_max / 12)

    # 限制合理范围
    salary_min = max(1, min(salary_min, 200))
    salary_max = max(salary_min + 1, min(salary_max, 300))

    job_dict['salary_min'] = int(salary_min)
    job_dict['salary_max'] = int(salary_max)
    job_dict['salary_avg'] = round((salary_min + salary_max) / 2, 1)

    # 5. 去除空白和HTML标签
    import re
    for field in ['description', 'requirements', 'title', 'company']:
        if field in job_dict and job_dict[field]:
            # 去除HTML标签
            text = re.sub(r'<[^>]+>', '', str(job_dict[field]))
            # 压缩多余空白
            text = re.sub(r'\s+', ' ', text).strip()
            job_dict[field] = text

    # 6. 确保必要字段不为空
    if not job_dict.get('title'):
        return None
    if not job_dict.get('company'):
        job_dict['company'] = '未知公司'

    return job_dict


def extract_salary_number(salary_str):
    """从薪资字符串中提取数值（K/月）"""
    import re
    if not salary_str:
        return 0

    # 匹配数字
    numbers = re.findall(r'(\d+\.?\d*)', str(salary_str))
    if not numbers:
        return 0

    value = float(numbers[0])

    # 如果是万/月
    if '万' in str(salary_str):
        value *= 10
    # 如果是年薪
    if '年' in str(salary_str):
        value /= 12

    return int(value)


def deduplicate_jobs(jobs, db_session=None):
    """去重：基于 title + company + city 组合键"""
    seen = set()
    unique_jobs = []

    for job in jobs:
        key = (job.get('title', ''), job.get('company', ''), job.get('city', ''))
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    return unique_jobs


def batch_clean_jobs(jobs):
    """批量清洗岗位数据"""
    cleaned = []
    for job in jobs:
        result = clean_job_data(job)
        if result:
            cleaned.append(result)

    # 去重
    cleaned = deduplicate_jobs(cleaned)

    return cleaned
