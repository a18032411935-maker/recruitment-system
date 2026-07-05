"""
文本处理工具 - 中文分词、技能提取等
"""
import re
import jieba


# 预定义技能词典，用于jieba分词
SKILL_DICT = {
    # 编程语言
    'Python', 'Java', 'C++', 'Go', 'Rust', 'Scala', 'SQL', 'Shell',
    # ML/DL框架
    'PyTorch', 'TensorFlow', 'Scikit-learn', 'XGBoost', 'Keras', 'JAX', 'ONNX',
    'Hugging Face', 'LangChain', 'LlamaIndex', 'MLflow', 'Kubeflow',
    # 大模型/NLP
    'Transformer', 'BERT', 'GPT', 'LLaMA', 'LoRA', 'RLHF',
    'Prompt Engineering', 'RAG', 'Agent', 'Vector Database',
    # 大数据处理
    'Spark', 'Flink', 'Kafka', 'Hadoop', 'Hive', 'HBase',
    'ClickHouse', 'Elasticsearch', 'Airflow',
    # 数据库/存储
    'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Milvus', 'Pinecone', 'Neo4j', 'TiDB',
    # MLOps/云原生
    'Docker', 'Kubernetes', 'AWS SageMaker', '阿里云PAI',
    'Jenkins', 'Terraform', 'Prometheus', 'Grafana',
    # 工具链
    'Git', 'Linux', 'Jupyter', 'Pandas', 'NumPy', 'Matplotlib', 'DVC',
    'Weights & Biases', 'Nginx',
    # 专业基础
    '算法设计', '数据结构', '概率统计', '线性代数',
    '特征工程', 'A/B测试', '模型评估', '数据可视化',
    # 领域知识
    '微服务', '分布式', '高并发', '机器学习', '深度学习', '自然语言处理',
    '计算机视觉', '推荐系统', '数据分析', '数据挖掘', '大模型', '多模态',
}

# 技能分类
SKILL_CATEGORIES = {
    '编程语言': {
        'Python', 'Java', 'C++', 'Go', 'Rust', 'Scala', 'SQL', 'Shell',
    },
    '机器学习框架': {
        'PyTorch', 'TensorFlow', 'Scikit-learn', 'XGBoost', 'Keras', 'JAX', 'ONNX',
    },
    '大模型与NLP': {
        'Hugging Face', 'LangChain', 'LlamaIndex', 'Transformer', 'BERT', 'GPT',
        'LLaMA', 'LoRA', 'RLHF', 'Prompt Engineering', 'RAG', 'Agent', 'Vector Database',
    },
    '大数据处理': {
        'Spark', 'Flink', 'Kafka', 'Hadoop', 'Hive', 'HBase',
        'ClickHouse', 'Elasticsearch', 'Airflow',
    },
    '数据库与存储': {
        'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Milvus', 'Pinecone',
        'Neo4j', 'TiDB',
    },
    'MLOps与云原生': {
        'Docker', 'Kubernetes', 'AWS SageMaker', '阿里云PAI',
        'Jenkins', 'Terraform', 'Prometheus', 'Grafana', 'MLflow', 'Kubeflow',
    },
    '工具链': {
        'Git', 'Linux', 'Jupyter', 'Pandas', 'NumPy', 'Matplotlib',
        'DVC', 'Weights & Biases', 'Nginx',
    },
    '专业基础': {
        '算法设计', '数据结构', '概率统计', '线性代数',
        '特征工程', 'A/B测试', '模型评估', '数据可视化',
    },
    '领域知识': {
        '微服务', '分布式', '高并发', '机器学习', '深度学习', '自然语言处理',
        '计算机视觉', '推荐系统', '数据分析', '数据挖掘', '大模型', '多模态',
    },
}


def add_skill_words_to_jieba():
    """向jieba添加技能词典"""
    for word in SKILL_DICT:
        jieba.add_word(word)


def extract_skills_from_text(text):
    """从文本中提取技能关键词"""
    if not text:
        return []

    words = jieba.cut(text)
    found_skills = set()

    for word in words:
        word = word.strip()
        if word in SKILL_DICT:
            found_skills.add(word)

    # 同时检查多词组合（如 "Spring Boot"）
    for skill in SKILL_DICT:
        if ' ' in skill and skill.lower() in text.lower():
            found_skills.add(skill)

    return list(found_skills)


def get_skill_category(skill_name):
    """获取技能分类"""
    for category, skills in SKILL_CATEGORIES.items():
        if skill_name in skills:
            return category
    return '其他'


def normalize_city(city_name):
    """标准化城市名称"""
    if not city_name:
        return city_name

    city_name = city_name.strip()
    # 去除后缀
    for suffix in ['市', '省', '自治区', '地区']:
        if city_name.endswith(suffix):
            city_name = city_name[:-len(suffix)]
            break

    # 城市名称映射
    city_map = {
        '北京': '北京', '北京市': '北京',
        '上海': '上海', '上海市': '上海',
        '深圳': '深圳', '深圳市': '深圳',
        '广州': '广州', '广州市': '广州',
        '杭州': '杭州', '杭州市': '杭州',
        '成都': '成都', '成都市': '成都',
    }

    return city_map.get(city_name, city_name)


def normalize_experience(exp_text):
    """标准化经验要求"""
    if not exp_text:
        return '不限'

    exp_text = exp_text.strip()

    if any(w in exp_text for w in ['应届', '毕业生', '校招']):
        return '应届生'
    if any(w in exp_text for w in ['不限', '无要求']):
        return '不限'
    if any(w in exp_text for w in ['10年', '十年', '10年以上']):
        return '10年以上'
    if any(w in exp_text for w in ['5年', '五年', '5-10']):
        return '5-10年'
    if any(w in exp_text for w in ['3年', '三年', '3-5']):
        return '3-5年'
    if any(w in exp_text for w in ['1年', '一年', '1-3']):
        return '1-3年'

    return '不限'


def normalize_education(edu_text):
    """标准化学历要求"""
    if not edu_text:
        return '不限'

    edu_text = edu_text.strip()

    if '博士' in edu_text:
        return '博士'
    if '硕士' in edu_text or '研究生' in edu_text:
        return '硕士'
    if '本科' in edu_text or '学士' in edu_text:
        return '本科'
    if '大专' in edu_text or '专科' in edu_text:
        return '大专'
    if any(w in edu_text for w in ['不限', '无要求']):
        return '不限'

    return '不限'
