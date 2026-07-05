"""
模拟招聘数据生成器 — AI/数据方向
聚焦人工智能、数据科学、大模型等专业领域
"""
import random
from datetime import date, timedelta


# ==================== 基础数据池 ====================

CITIES = [
    '北京', '上海', '深圳', '广州', '杭州', '成都', '武汉', '南京',
    '西安', '长沙', '重庆', '苏州', '合肥', '天津', '东莞', '青岛',
    '郑州', '佛山', '宁波', '厦门',
]

DISTRICTS = {
    '北京': ['朝阳区', '海淀区', '西城区', '东城区', '丰台区', '大兴区', '昌平区'],
    '上海': ['浦东新区', '徐汇区', '静安区', '黄浦区', '杨浦区', '闵行区', '长宁区'],
    '深圳': ['南山区', '福田区', '罗湖区', '宝安区', '龙岗区', '龙华区'],
    '广州': ['天河区', '海珠区', '越秀区', '番禺区', '白云区', '黄埔区'],
    '杭州': ['西湖区', '滨江区', '余杭区', '拱墅区', '上城区', '萧山区'],
    '成都': ['高新区', '武侯区', '锦江区', '成华区', '金牛区'],
    '武汉': ['洪山区', '武昌区', '江汉区', '光谷', '汉阳区'],
    '南京': ['鼓楼区', '建邺区', '玄武区', '江宁区', '秦淮区'],
    '西安': ['雁塔区', '高新区', '未央区', '碑林区'],
    '合肥': ['高新区', '蜀山区', '包河区', '滨湖新区'],
    '长沙': ['岳麓区', '高新区', '开福区', '芙蓉区'],
    '重庆': ['渝北区', '江北区', '南岸区', '九龙坡区'],
    '苏州': ['工业园区', '高新区', '姑苏区', '吴中区'],
}

# --- 技能树（聚焦 AI/数据） ---
ALL_SKILLS = {
    '编程语言': [
        'Python', 'Java', 'C++', 'Go', 'Rust', 'Scala', 'Shell', 'SQL',
    ],
    '机器学习/深度学习': [
        'PyTorch', 'TensorFlow', 'Scikit-learn', 'XGBoost', 'Keras',
        'JAX', 'ONNX', 'Hugging Face', 'LangChain', 'LlamaIndex',
        'MLflow', 'Kubeflow',
    ],
    '大模型/NLP': [
        'Transformer', 'BERT', 'GPT', 'LLaMA', 'LoRA', 'RLHF',
        'Prompt Engineering', 'RAG', 'Agent', 'Vector Database',
    ],
    '大数据处理': [
        'Spark', 'Flink', 'Kafka', 'Hadoop', 'Hive', 'HBase',
        'ClickHouse', 'Elasticsearch', 'Airflow',
    ],
    '数据库/存储': [
        'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Milvus',
        'Pinecone', 'Neo4j', 'TiDB',
    ],
    'MLOps/云原生': [
        'Docker', 'Kubernetes', 'AWS SageMaker', '阿里云PAI',
        'Jenkins', 'Terraform', 'Prometheus', 'Grafana',
    ],
    '工具链': [
        'Git', 'Linux', 'Jupyter', 'Pandas', 'NumPy', 'Matplotlib',
        'DVC', 'Weights & Biases', 'Nginx',
    ],
    '专业基础': [
        '算法设计', '数据结构', '概率统计', '线性代数',
        '特征工程', 'A/B测试', '模型评估', '数据可视化',
    ],
}

# --- 岗位定义 (行业, 岗位, 最低薪资K, 最高薪资K) ---
AI_JOBS = {
    '人工智能/机器学习': [
        ('算法工程师', 25, 65),
        ('机器学习工程师', 28, 68),
        ('深度学习工程师', 30, 70),
        ('NLP工程师', 28, 65),
        ('计算机视觉工程师', 28, 65),
        ('AI应用工程师', 25, 60),
        ('推荐算法工程师', 30, 70),
        ('强化学习研究员', 35, 80),
        ('AI产品经理', 22, 55),
    ],
    '大模型/生成式AI': [
        ('大模型算法工程师', 40, 90),
        ('大模型训练工程师', 45, 100),
        ('大模型推理优化工程师', 40, 85),
        ('Prompt工程师', 25, 55),
        ('AI Agent开发工程师', 30, 65),
        ('RAG应用开发工程师', 28, 60),
    ],
    '大数据/数据科学': [
        ('数据分析师', 12, 38),
        ('数据科学家', 25, 60),
        ('数据工程师', 18, 48),
        ('大数据开发工程师', 20, 55),
        ('数据运维工程师(MLOps)', 22, 55),
        ('商业智能分析师', 15, 40),
        ('数据治理工程师', 18, 45),
    ],
    'AI基础设施/云原生': [
        ('AI平台开发工程师', 28, 60),
        ('GPU集群运维工程师', 25, 55),
        ('Python开发工程师', 18, 45),
        ('Golang开发工程师', 20, 50),
        ('后端开发工程师(AI)', 22, 55),
    ],
}

EXPERIENCE_LEVELS = ['不限', '应届生', '1-3年', '3-5年', '5-10年', '10年以上']
EDUCATION_LEVELS = ['不限', '大专', '本科', '硕士', '博士']

COMPANY_PREFIX = [
    '字节', '阿里', '腾讯', '百度', '华为', '美团', '京东', '网易', '滴滴',
    '快手', '商汤', '旷视', '科大讯飞', '依图', '云从', '第四范式',
    'Minimax', '智谱', '月之暗面', '百川', '零一', '阶跃',
    '幻方', '深势', '澜舟', '循环', '硅基', '西湖',
    '星辰', '远航', '锐思', '启明', '蓝鲸', '麒麟', '银河', '云帆',
]
COMPANY_SUFFIX = [
    '科技', '技术', '人工智能', '智能科技', '数据科技', '信息技术',
    'AI', '云计算', '科技有限公司', '智能技术',
]
COMPANY_FULL = [
    '字节跳动', '阿里巴巴', '腾讯科技', '百度在线', '华为技术',
    '美团', '快手科技', '商汤科技', '科大讯飞', 'MiniMax',
    '智谱AI', '月之暗面', '百川智能', '零一万物', '阶跃星辰',
    'DeepSeek', '幻方量化', '旷视科技', '依图科技', '云从科技',
    '第四范式', '循环智能', '硅基流动', '深势科技', '蚂蚁集团',
]

# --- 岗位描述（聚焦 AI/数据） ---
JOB_DESCRIPTIONS = {
    '算法工程师': (
        '负责推荐/搜索/广告等核心业务算法的研发与优化，包括特征工程、'
        '模型训练和在线效果评估。持续跟进前沿算法进展，将新技术落地到实际业务场景，'
        '推动核心指标的持续提升。'
    ),
    '机器学习工程师': (
        '负责机器学习模型的开发、训练和部署，构建端到端的ML Pipeline。'
        '参与特征平台和模型管理系统的建设，推进MLOps实践落地。'
        '与数据科学团队协作，将实验性模型转化为生产级服务。'
    ),
    '深度学习工程师': (
        '负责深度学习模型的架构设计、训练优化和模型压缩。'
        '研究和实现最新的网络结构（Transformer/GNN/Diffusion等），'
        '解决大规模分布式训练中的效率瓶颈。'
    ),
    'NLP工程师': (
        '负责自然语言处理相关算法研发，包括文本分类、命名实体识别、'
        '文本生成、语义理解等。参与大语言模型的微调和应用开发，'
        '构建智能对话、文档理解等NLP产品。'
    ),
    '计算机视觉工程师': (
        '负责计算机视觉算法的研发与优化，包括目标检测、图像分割、'
        '图像生成、视频理解等方向。将CV技术落地到安防、自动驾驶、'
        '医疗影像等实际场景。'
    ),
    'AI应用工程师': (
        '负责将AI模型集成到实际产品中，包括API服务开发、模型部署、'
        '推理优化和性能监控。需要熟悉常见的模型服务框架（Triton/TorchServe/vLLM），'
        '具备良好的工程落地能力。'
    ),
    '推荐算法工程师': (
        '负责推荐系统核心算法的设计、实现和优化，包括召回、粗排、精排、重排全链路。'
        '深入理解业务场景，通过多目标优化、强化学习等技术提升推荐效果和用户体验。'
    ),
    '大模型算法工程师': (
        '负责大规模语言模型的预训练、SFT微调和RLHF对齐。'
        '研究和改进模型架构（MoE/长上下文/多模态），'
        '参与训练基础设施的建设和优化。'
    ),
    '大模型训练工程师': (
        '负责大模型训练系统的建设和优化，包括分布式训练框架、'
        '数据Pipeline、Checkpoint管理等。解决千卡规模训练中的'
        '通信、存储、稳定性等工程挑战。'
    ),
    'AI Agent开发工程师': (
        '负责AI Agent系统的设计与开发，包括工具调用、记忆管理、'
        '多Agent协作等核心能力。基于大语言模型构建自主任务执行系统，'
        '实现复杂工作流的智能化。'
    ),
    'RAG应用开发工程师': (
        '负责RAG（检索增强生成）应用的开发与优化，包括文档解析、'
        '向量检索、混合搜索、重排序等模块。构建企业级知识库和智能问答系统，'
        '持续提升检索召回率和回答准确率。'
    ),
    '数据分析师': (
        '负责业务数据的采集、清洗和分析，构建指标体系，输出数据洞察。'
        '使用SQL和Python进行数据处理，通过数据可视化呈现分析结果，'
        '以数据驱动业务决策和产品优化。'
    ),
    '数据科学家': (
        '负责从海量数据中发现业务规律和机会，设计科学的实验方案（A/B测试），'
        '建立预测模型和用户画像系统。将数据分析结果转化为可落地的业务策略，'
        '推动增长和效率提升。'
    ),
    '数据工程师': (
        '负责数据平台的建设与维护，设计和开发数据仓库、数据湖架构。'
        '构建ETL/ELT数据管道，保障数据质量和时效性。'
        '开发数据处理工具和框架，支撑数据科学和AI团队的工作。'
    ),
    '大数据开发工程师': (
        '负责大数据计算平台的开发和优化，使用Spark/Flink等框架'
        '处理PB级数据。设计和实现实时和离线数据处理方案，'
        '保障数据服务的稳定性和性能。'
    ),
    '数据运维工程师(MLOps)': (
        '负责机器学习平台的运维和优化，包括模型版本管理、自动化部署、'
        '模型监控和告警。构建CI/CD/CT流水线，提升模型迭代效率和质量。'
        '保障线上推理服务的稳定性和SLA。'
    ),
    'AI平台开发工程师': (
        '负责AI基础设施平台的设计与开发，包括GPU集群调度、模型训练平台、'
        '推理服务平台等。构建统一的资源管理和任务调度系统，提升AI研发效率。'
    ),
    'Python开发工程师': (
        '负责AI相关后端服务的开发和维护，使用Python构建高性能API服务。'
        '参与数据处理管道、模型服务和自动化工具的开发，编写高质量的技术文档。'
    ),
    'Golang开发工程师': (
        '负责AI基础设施和中间件的开发，使用Go构建高性能、高并发的后端服务。'
        '参与推理网关、消息队列、分布式存储等核心组件的设计与实现。'
    ),
    '后端开发工程师(AI)': (
        '负责AI产品的后端架构设计和开发，构建稳定、可扩展的服务端系统。'
        '参与模型服务化部署、API网关建设，优化系统性能和可靠性。'
    ),
}

REQUIREMENT_TEMPLATES = [
    (
        '1. 计算机/数学/统计相关专业，{edu}学历；\n'
        '2. {exp}相关工作经验；\n'
        '3. 熟练掌握{skills}；\n'
        '4. 具备扎实的算法基础和工程实现能力；\n'
        '5. 良好的论文阅读和技术调研能力。'
    ),
    (
        '1. {edu}及以上学历，AI/计算机/数学相关专业；\n'
        '2. 具有{exp}AI/数据相关经验；\n'
        '3. 精通{skills}；\n'
        '4. 有实际项目落地经验，能独立完成从数据处理到模型部署的全链路；\n'
        '5. 有顶会论文或开源项目贡献者优先。'
    ),
    (
        '1. 学历要求{edu}，专业背景不限但需有扎实的技术功底；\n'
        '2. {exp}开发经验，有{skills}的实践经验；\n'
        '3. 良好的工程习惯（代码规范、测试、文档）；\n'
        '4. 热爱技术，持续关注AI领域最新进展；\n'
        '5. 有Kaggle/Kaggle竞赛经验或开源贡献优先。'
    ),
]


def generate_company_name():
    """生成公司名称"""
    r = random.random()
    if r < 0.35:
        return random.choice(COMPANY_FULL)
    if r < 0.75:
        return random.choice(COMPANY_PREFIX) + random.choice(COMPANY_SUFFIX)
    # 知名企业 + 部门
    return random.choice(COMPANY_FULL)


def generate_salary(job_title, industry, city):
    """根据岗位和城市生成薪资"""
    for ind, titles in AI_JOBS.items():
        for title, base_min, base_max in titles:
            if title == job_title:
                # 一线城市上浮
                tier1 = ['北京', '上海', '深圳']
                tier2 = ['广州', '杭州']
                if city in tier1:
                    factor = random.uniform(1.15, 1.35)
                elif city in tier2:
                    factor = random.uniform(1.05, 1.20)
                else:
                    factor = random.uniform(0.75, 0.95)

                sal_min = max(3, int(base_min * factor + random.randint(-3, 3)))
                sal_max = max(sal_min + 3, int(base_max * factor + random.randint(-5, 8)))
                return sal_min, sal_max

    return random.randint(8, 20), random.randint(25, 55)


def generate_skills(job_title):
    """根据 AI/数据 岗位生成精确匹配的技能"""
    skills = set()

    title = job_title.lower()

    skill_map = {
        '大模型': ['Python', 'PyTorch', 'Transformer', 'DeepSpeed', 'Megatron',
                   'Hugging Face', 'Docker', 'Linux'],
        'nlp': ['Python', 'PyTorch', 'Transformer', 'BERT', 'Hugging Face',
                'LangChain', 'RAG', 'SQL'],
        '计算机视觉': ['Python', 'PyTorch', 'TensorFlow', 'OpenCV', 'ONNX',
                      'Docker', 'Linux', 'CUDA'],
        '推荐算法': ['Python', 'PyTorch', 'Spark', 'Kafka', 'Redis',
                    'XGBoost', 'TensorFlow', 'A/B测试'],
        '机器学习': ['Python', 'PyTorch', 'Scikit-learn', 'XGBoost', 'Pandas',
                    'MLflow', 'Docker', '特征工程'],
        '深度学习': ['Python', 'PyTorch', 'TensorFlow', 'CUDA', 'JAX',
                    'ONNX', 'Docker', '模型评估'],
        '算法工程师': ['Python', 'PyTorch', 'Spark', '数据结构', '算法设计',
                     '特征工程', 'A/B测试', 'SQL'],
        '数据科学': ['Python', 'Pandas', 'Scikit-learn', 'SQL', 'Spark',
                    '概率统计', 'A/B测试', '数据可视化'],
        '数据分析': ['SQL', 'Python', 'Pandas', 'Excel/Tableau', '数据可视化',
                    '概率统计', 'Hive', 'ClickHouse'],
        '数据工程': ['Python', 'Spark', 'Flink', 'Hive', 'Airflow',
                    'Kafka', 'SQL', 'Docker'],
        '大数据': ['Java', 'Scala', 'Spark', 'Hadoop', 'Hive',
                  'Flink', 'Kafka', 'ClickHouse'],
        'mlops': ['Docker', 'Kubernetes', 'Jenkins', 'MLflow', 'Kubeflow',
                  'Prometheus', 'Grafana', 'Linux'],
        'python开发': ['Python', 'Django', 'Flask', 'FastAPI', 'MySQL',
                      'Redis', 'Docker', 'Kubernetes'],
        'golang': ['Go', 'Kubernetes', 'Docker', 'gRPC', 'Redis',
                   'MySQL', 'Linux', 'Prometheus'],
        '后端开发': ['Python', 'Go', 'Django', 'FastAPI', 'MySQL',
                    'Redis', 'Docker', 'Kubernetes'],
        'ai应用': ['Python', 'PyTorch', 'Flask', 'FastAPI', 'Docker',
                  'Redis', 'SQL', 'Linux'],
        'ai平台': ['Python', 'Go', 'Kubernetes', 'Docker', 'Terraform',
                  'AWS/阿里云', 'Prometheus', 'Jenkins'],
        'gpu集群': ['Linux', 'Kubernetes', 'Docker', 'CUDA', 'Slurm',
                   'NVIDIA生态', 'Prometheus', 'Python'],
        '推理优化': ['C++', 'CUDA', 'TensorRT', 'ONNX', 'Python',
                    'Linux', 'vLLM', 'Triton Server'],
        'prompt': ['Python', 'Prompt Engineering', 'LangChain', 'LlamaIndex',
                   'RAG', 'Hugging Face', 'SQL', 'Docker'],
        'agent': ['Python', 'LangChain', 'LLaMA', 'GPT', 'Docker',
                 'RAG', 'FastAPI', 'SQL'],
        'rag': ['Python', 'LangChain', 'Vector Database', 'Elasticsearch',
                'Milvus', 'RAG', 'Hugging Face', 'FastAPI'],
        '强化学习': ['Python', 'PyTorch', 'RLlib', 'Gym', 'TensorFlow',
                    '概率统计', 'Docker', 'Linux'],
        'ai产品经理': ['需求分析', '数据分析', 'A/B测试', 'Python', 'SQL',
                      '大模型应用', '项目管理', '用户研究'],
        '商业智能': ['SQL', 'Python', 'Pandas', '数据可视化', 'ClickHouse',
                   'Excel/BI工具', '统计学', 'ETL'],
        '数据治理': ['SQL', 'Python', 'Hive', '数据质量管理', '元数据管理',
                    'Spark', 'Airflow', 'Java'],
    }

    # 精确匹配
    matched = False
    for keyword, skill_pool in skill_map.items():
        if keyword in title:
            skills.update(random.sample(skill_pool, min(5, len(skill_pool))))
            matched = True
            break

    if not matched:
        # 通用匹配
        for keyword, skill_pool in skill_map.items():
            if any(w in title for w in keyword.split()):
                skills.update(random.sample(skill_pool, min(4, len(skill_pool))))
                matched = True
                break

    if not matched:
        skills.update(['Python', 'SQL', 'Git', 'Linux', 'Docker'])

    # 补充通用 AI 技能
    extras = ['Git', 'Linux', 'Python', 'SQL', 'Docker']
    for extra in extras:
        if extra not in skills and random.random() < 0.4:
            skills.add(extra)

    return list(skills)[:7]


def generate_seed_data(num_jobs=500):
    """生成 AI/数据 方向招聘数据"""
    jobs = []
    today = date.today()
    all_titles = []
    for titles in AI_JOBS.values():
        all_titles.extend(titles)

    for i in range(num_jobs):
        # 随机选择行业和岗位
        industry = random.choice(list(AI_JOBS.keys()))
        job_title, _, _ = random.choice(AI_JOBS[industry])

        # 城市（一线城市权重高，因 AI 岗位集中）
        tier1 = ['北京', '上海', '深圳', '杭州', '广州']
        tier2 = ['成都', '武汉', '南京', '苏州', '合肥', '西安']
        tier3 = ['长沙', '重庆', '天津', '东莞', '青岛', '郑州', '佛山', '宁波', '厦门']
        city = random.choices(
            tier1 + tier2 + tier3,
            weights=[20]*len(tier1) + [8]*len(tier2) + [3]*len(tier3),
            k=1
        )[0]
        district = random.choice(DISTRICTS.get(city, ['中心区']))

        # 薪资
        salary_min, salary_max = generate_salary(job_title, industry, city)

        # 经验（AI 岗偏中高级）
        exp_weights = [3, 8, 28, 35, 20, 6]  # 3-5年, 5-10年为主
        experience = random.choices(EXPERIENCE_LEVELS, weights=exp_weights, k=1)[0]

        # 学历（AI 岗本科起步，硕士为主）
        edu_weights = [1, 10, 48, 33, 8]
        education = random.choices(EDUCATION_LEVELS, weights=edu_weights, k=1)[0]

        # 技能
        skills = generate_skills(job_title)

        # 职位描述
        desc = JOB_DESCRIPTIONS.get(
            job_title,
            f'负责{job_title}相关工作，参与AI/数据平台的开发和维护，与数据科学和工程团队协作完成业务目标。'
        )

        # 任职要求
        req_template = random.choice(REQUIREMENT_TEMPLATES)
        skill_text = '、'.join(random.sample(skills, min(4, len(skills))))
        requirements = req_template.format(
            edu=education, exp=experience, skills=skill_text,
        )

        # 发布日期
        days_ago = random.randint(0, 45)
        publish_date = today - timedelta(days=days_ago)

        company = generate_company_name()

        jobs.append({
            'title': job_title,
            'company': company,
            'city': city,
            'district': district,
            'salary_min': salary_min,
            'salary_max': salary_max,
            'salary_avg': round((salary_min + salary_max) / 2, 1),
            'experience': experience,
            'education': education,
            'description': desc,
            'requirements': requirements,
            'industry': industry,
            'job_type': random.choices(
                ['全职', '全职', '全职', '实习'],
                weights=[80, 10, 5, 5]
            )[0],
            'source': '模拟数据',
            'source_url': '',
            'publish_date': publish_date,
            'skills': skills,
        })

    return jobs


if __name__ == '__main__':
    data = generate_seed_data(10)
    for d in data:
        print(f"{d['title']} | {d['company']} | {d['city']} | "
              f"{d['salary_min']}-{d['salary_max']}K | {d['industry']}")
        print(f"  技能: {d['skills']}")
        print(f"  学历: {d['education']} | 经验: {d['experience']}")
        print(f"  {d['description'][:100]}...")
        print()
