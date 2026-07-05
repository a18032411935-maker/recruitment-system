"""
应用配置文件
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'recruitment-system-secret-key-2024')

    # 数据库 - SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "recruitment.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 爬虫配置
    SCRAPER_DELAY = 2  # 请求间隔(秒)
    SCRAPER_TIMEOUT = 10  # 请求超时(秒)
    USE_REAL_SCRAPER = os.environ.get('USE_REAL_SCRAPER', 'false').lower() == 'true'

    # AI 问答 (DeepSeek API) — 请设置环境变量后使用
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    DEEPSEEK_MODEL = 'deepseek-v4-flash'
    DEEPSEEK_API_URL = 'https://api.deepseek.com/v1/chat/completions'

    # 数据清洗
    MAX_SALARY = 100  # 最高薪资上限(K/月)
    MIN_SALARY = 2    # 最低薪资下限(K/月)

    # 推荐系统
    RECOMMEND_TOP_N = 20  # 推荐返回数量
    SKILL_WEIGHT = 0.40      # 技能匹配权重
    EXPERIENCE_WEIGHT = 0.20 # 经验匹配权重
    EDUCATION_WEIGHT = 0.20  # 学历匹配权重
    CITY_WEIGHT = 0.10       # 城市匹配权重
    SALARY_WEIGHT = 0.10     # 薪资匹配权重
