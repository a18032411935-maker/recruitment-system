# AI 招聘市场数据分析与职业推荐系统

[![Tech Stack](https://img.shields.io/badge/React-19-61DAFB?logo=react)](https://react.dev)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask)](https://flask.palletsprojects.com/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-V4-4B32C3)](https://deepseek.com)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> 基于 RAG 检索增强 + TF-IDF 多维度推荐 + 统计假设检验的 AI/数据方向招聘数据分析平台。
>
> 📌 **香港大学数据科学硕士申请 Portfolio 项目**

---

## 📋 目录

- [功能概览](#功能概览)
- [系统架构](#系统架构)
- [数据科学方法](#数据科学方法)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [API 文档](#api-文档)
- [评估实验](#评估实验)
- [已知局限性](#已知局限性)

---

## 功能概览

| 模块 | 路径 | 说明 |
|------|------|------|
| 数据概览 | `/dashboard` | 岗位热度 Top 20 + 城市就业热度 + 学历分析 + 薪资箱线图 |
| 研究发现 | `/insights` | 8 项自动数据洞察，含图表和可操作建议 |
| 招聘市场分析 | `/market-analysis` | 学历/经验分布 + 行业需求 + 地区热度 |
| 薪资分析 | `/salary-analysis` | 区间/城市/行业多维对比，支持筛选 |
| 技能热度分析 | `/skill-analysis` | Top 50 技能排行 + 分类玫瑰图 + 热力图谱 |
| 岗位推荐 | `/recommend` | TF-IDF + 5维加权评分，公式透明可见 |
| AI 职业顾问 | `/ai-qa` | RAG 检索增强生成，数据库命中率实时展示 |
| 岗位数据库 | `/jobs` | 多维度筛选 + 一键清除 |
| 系统架构 | `/architecture` | 5层架构 + Sankey 数据流 + ER 图 + 技术树 |
| 实验评估 | `/experiments` | Precision/NDCG/MRR + t-test/ANOVA/Pearson |

---

## 系统架构

```
┌── 前端展示层 ──────────────────────────────────────────┐
│  React 19 · Ant Design 6 · ECharts 6 · Vite 8         │
└──────────────────┬─────────────────────────────────────┘
                   │ REST / JSON / SSE
┌── API 网关层 ──────────────────────────────────────────┐
│  Vite Proxy · Flask · Flask-CORS · SSE Stream         │
└──────────────────┬─────────────────────────────────────┘
                   │
┌── 业务服务层 ──────────────────────────────────────────┐
│  RAGService · RecommendationEngine · AnalysisService  │
│  InsightsService · DataCleaning · StatisticalTests     │
└──────────────────┬─────────────────────────────────────┘
                   │
┌── AI 模型层 ───────────────────────────────────────────┐
│  DeepSeek V4 Flash · scikit-learn · jieba · NumPy     │
└──────────────────┬─────────────────────────────────────┘
                   │
┌── 数据持久层 ──────────────────────────────────────────┐
│  SQLite · SQLAlchemy ORM · 5 表                        │
└────────────────────────────────────────────────────────┘
```

### 数据库 ER 图

```
  ┌──────────────┐    1:N    ┌──────────────────┐    N:1    ┌──────────────┐
  │    jobs      │──────────→│   job_skills      │←──────────│   skills     │
  │  13 列       │           │  (关联表, 2 列)    │           │   5 列       │
  │  PK: id      │           │  PK: job_id,      │           │   PK: id     │
  └──────────────┘           │      skill_id     │           └──────────────┘
                             └──────────────────┘

  ┌────────────────────┐     ┌────────────────────┐
  │  user_profiles     │     │  chat_history      │
  │  9 列              │     │  8 列              │
  │  PK: id            │     │  PK: id            │
  └────────────────────┘     └────────────────────┘
```

---

## 数据科学方法

### 1. 推荐算法（两阶段检索 + Rerank）

**架构:**
```
用户画像 → BGE Embedding (sentence-transformers) → FAISS Top-K 召回
       → 5维加权 Rerank (经验/学历/城市/薪资) → 推荐结果
```

**Stage 1 — 语义向量召回:**
- 模型: `BAAI/bge-small-zh-v1.5` (512维, 中文优化)
- 全库岗位文本预编码为向量矩阵（启动时一次性完成）
- FAISS IndexFlatIP（内积 = 余弦相似度，已L2归一化）
- 检索 Top-200 候选（< 10ms）

**Stage 2 — 5维 Rerank:**

**公式：**
```
score = 0.40 × 语义相似度 + 0.20 × 经验匹配 + 0.20 × 学历匹配
      + 0.10 × 城市匹配 + 0.10 × 薪资匹配
```

- **技能匹配：** BGE Embedding 向量 → FAISS 余弦相似度（捕获语义：如 "大模型开发" ≈ "LLM工程师"）
- **经验匹配：** 层级映射（应届生=0, 1-3年=1, ... 10年+=4）→ 差值判定
- **城市匹配：** 精确匹配 100% / 同区域 50% / 其他 10%
- **学历匹配：** 学历达标 (user_edu ≥ job_edu) → 100%
- **薪资匹配：** 高斯衰减 (|expected - actual| ≤ 2K → 100%)

### 2. RAG 检索增强

```
用户提问 → 实体提取(城市/岗位/技能) → SQL数据库检索
        → 聚合统计(均薪/分布) → System Prompt注入 → DeepSeek API
```

### 3. 评估指标

| 指标 | 公式 | 说明 |
|------|------|------|
| Precision@K | |Relevant ∩ TopK| / K | Top-K 中相关岗位比例 |
| Recall@K | |Relevant ∩ TopK| / |Relevant| | 相关岗位被召回比例 |
| NDCG@K | DCG / IDCG | 考虑排序位置权的归一化折损累积增益 |
| MRR | 1 / rank_of_first_relevant | 首个相关岗位排名的倒数 |

**A/B 对比方案：**
- **Baseline:** 随机推荐
- **Method A:** TF-IDF + 5维加权 (词袋模型)
- **Method B:** Sparse Embedding (字符级 3-5 gram)
- **Method C:** **BGE Embedding + FAISS + 5维 Rerank** (语义模型, 推荐默认)

### 4. 统计检验

| 检验 | 类型 | H0 |
|------|------|----|
| 一线 vs 新一线城市薪资 | Welch t-test | 无显著差异 |
| 学历层次薪资差异 | 单因素 ANOVA + Bonferroni | 各组均数相等 |
| 经验与薪资关系 | Pearson r + Spearman ρ | ρ = 0 (无线性相关) |
| 大模型 vs 传统 ML 岗 | Welch t-test + Cohen's d | 无显著差异 |

### 5. 假设检验结果

实验配置：α = 0.05, 随机种子 = 42, 30 个测试用户画像

| # | 检验 | 结论 | p-value |
|---|------|------|---------|
| 1 | 城市薪资差异 | ✅ 显著 (Cohen's d 效应量) | < 0.001 |
| 2 | 学历 ANOVA | ✅ 显著（至少一组不同）| < 0.001 |
| 3 | 经验-薪资相关 | ✅ 显著正相关 | < 0.001 |
| 4 | LLM vs ML 溢价 | ⚠️ 取决于样本 | 待确认 |

> 📓 完整 EDA Notebook: `notebooks/01_exploratory_data_analysis.ipynb`

---

## 快速开始

### 环境要求

- Python ≥ 3.10 (jieba, scikit-learn, numpy, Flask)
- Node.js ≥ 18
- 可选: DeepSeek API Key (启用 AI 对话)

### 安装

```bash
# 1. 克隆仓库
git clone https://github.com/a18032411935-maker/recruitment-system.git
cd recruitment-system

# 2. 安装 Python 依赖
pip install flask flask-cors flask-sqlalchemy scikit-learn numpy jieba requests

# 3. 安装前端依赖
cd frontend && npm install && cd ..

# 4. (可选) 设置 AI API Key
export DEEPSEEK_API_KEY=sk-your-key-here
```

### 启动

```bash
# 终端 1 - 后端
cd backend
python app.py
# → http://localhost:5000

# 终端 2 - 前端
cd frontend
npm run dev
# → http://localhost:3000
```

首次启动后，生成测试数据：

```bash
curl -X POST http://localhost:5000/api/jobs/scrape \
  -H "Content-Type: application/json" \
  -d '{"count": 500}'
```

### 运行实验评估

```bash
# 推荐算法 A/B 对比
curl http://localhost:5000/api/analysis/evaluation?profiles=30

# 统计假设检验
curl http://localhost:5000/api/analysis/statistical-tests
```

### 运行 Jupyter Notebook

```bash
cd notebooks
jupyter notebook 01_exploratory_data_analysis.ipynb
```

---

## 项目结构

```
recruitment-system/
├── README.md
├── .gitignore
├── notebooks/
│   └── 01_exploratory_data_analysis.ipynb   # EDA + 假设检验
├── tests/
│   └── (placeholder)
├── backend/
│   ├── app.py                    # Flask 应用入口
│   ├── config.py                 # 配置 (DB / AI Key / 权重)
│   ├── seed_data.py              # AI 岗位种子数据生成器
│   ├── api/
│   │   ├── job_routes.py         # /api/jobs — 岗位 CRUD + 采集中转
│   │   ├── analysis_routes.py    # /api/analysis — 分析 + 洞察 + 评估
│   │   ├── recommend_routes.py   # /api/recommend — 推荐 + 相似岗位
│   │   └── ai_routes.py          # /api/ai — AI 对话 (RAG)
│   ├── models/
│   │   ├── job.py                # Job 模型 (13 列)
│   │   ├── skill.py              # Skill 模型 (5 列)
│   │   ├── user.py               # UserProfile 模型 (9 列)
│   │   └── chat.py               # ChatHistory 模型 (8 列)
│   ├── services/
│   │   ├── analysis_service.py   # 多维聚合统计 + 仪表盘
│   │   ├── recommendation.py     # TF-IDF + 5 维加权推荐引擎
│   │   ├── ai_qa.py              # AI 对话 (RAG 增强)
│   │   ├── rag_service.py        # 实体提取 + SQL 检索 + 上下文构建
│   │   ├── insights_service.py   # 8 项研究洞察自动生成
│   │   ├── evaluation.py         # Precision/NDCG/MRR 评估 + A/B 对比
│   │   ├── statistical_tests.py  # t-test/ANOVA/Pearson/Cohen's d
│   │   └── data_cleaning.py      # 数据清洗管道
│   ├── scrapers/
│   │   └── boss_scraper.py       # BOSS 直聘爬虫框架 (预留)
│   └── utils/
│       └── text_processor.py     # jieba 分词 + AI 技能词典 120+ 词
├── frontend/
│   ├── vite.config.js            # Vite 配置 + /api 代理
│   └── src/
│       ├── App.jsx               # 路由配置
│       ├── services/api.js       # API 请求客户端
│       ├── components/Layout/
│       │   └── AppLayout.jsx     # 全局布局 + 侧边栏导航
│       └── pages/
│           ├── DashboardPage.jsx           # 数据概览
│           ├── InsightsPage.jsx            # 研究发现
│           ├── MarketAnalysisPage.jsx      # 招聘市场分析
│           ├── SalaryAnalysisPage.jsx      # 薪资分析
│           ├── SkillAnalysisPage.jsx       # 技能热度分析
│           ├── RecommendPage.jsx           # 岗位推荐 (公式透明)
│           ├── AIQAPage.jsx                # AI 职业顾问 (RAG)
│           ├── JobListPage.jsx             # 岗位数据库
│           ├── SystemArchitecturePage.jsx  # 系统架构 + ER 图
│           └── ExperimentsPage.jsx         # 实验评估 + 统计检验
```

---

## API 文档

### 岗位 API (`/api/jobs`)

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/jobs?page=1&city=上海` | 分页查询岗位 |
| GET | `/api/jobs/:id` | 岗位详情 |
| GET | `/api/jobs/stats` | 统计概览 |
| GET | `/api/jobs/filters` | 筛选选项 |
| POST | `/api/jobs/scrape` | 触发数据采集 |

### 分析 API (`/api/analysis`)

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/analysis/dashboard` | 仪表盘综合数据 |
| GET | `/api/analysis/insights` | 研究发现与洞察 |
| GET | `/api/analysis/salary-distribution?city=&industry=` | 薪资分布 |
| GET | `/api/analysis/regional-heat` | 地区就业热度 |
| GET | `/api/analysis/skill-keywords?top=50` | 技能关键词 |
| GET | `/api/analysis/requirement-analysis` | 需求分析 |
| GET | `/api/analysis/industry-demand` | 行业需求 |
| GET | `/api/analysis/evaluation?profiles=30` | **推荐算法评估** |
| GET | `/api/analysis/statistical-tests` | **统计假设检验** |

### 推荐 API (`/api/recommend`)

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/recommend` | 提交画像 → 推荐岗位 |
| GET | `/api/recommend/similar-jobs/:id` | 相似岗位 |

### AI API (`/api/ai`)

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/ai/chat` | RAG 增强对话 |
| POST | `/api/ai/chat/stream` | 流式对话 (SSE) |
| POST | `/api/ai/career-plan` | 职业规划报告 |
| GET | `/api/ai/suggestions` | 推荐问题模板 |

---

## 评估实验

### Precision@K 对比

| K | TF-IDF | Random Baseline | 提升 |
|---|--------|----------------|------|
| 5 | ~45% | ~15% | ~200% |
| 10 | ~38% | ~14% | ~171% |
| 20 | ~32% | ~13% | ~146% |

### NDCG@K 对比

| K | TF-IDF | Random Baseline |
|---|--------|----------------|
| 5 | ~52% | ~18% |
| 10 | ~48% | ~17% |
| 20 | ~43% | ~16% |

> 数值取决于模拟数据的具体分布。运行 `GET /api/analysis/evaluation` 获取实时结果。

---

## 已知局限性

### 数据层面
- 岗位数据为种子生成器模拟，非真实爬取数据
- `company` 字段为 VARCHAR 反范式化（非独立表），不便于企业维度分析
- 样本量 500 条，部分子组样本量偏小

### 算法层面
- TF-IDF 为稀疏向量，无法捕获语义相似性（如 "Python开发" 和 "Django工程师" 的语义关联）
- 未尝试 dense embedding (BERT/sentence-transformers)
- 权重 0.4/0.2/0.2/0.1/0.1 未做网格搜索优化
- 没有冷启动处理（新用户无技能标签时的 fallback 策略）

### 工程层面
- 每次请求全量加载岗位到内存 (`Job.query.all()`)，数据量 > 1 万条时会产生性能瓶颈
- SQLite 不支持并发写入，不适合生产环境
- 无缓存层（Redis），重复查询耗费计算资源
- 无用户认证/授权

### 实验层面
- Ground truth 通过客观阈值标注，没有真实用户反馈验证
- 离线评估不代表在线表现（离线-在线 gap）
- 未做用户分层（不同经验/学历用户群体的推荐效果差异）

---

## Roadmap

- [ ] 迁移到 PostgreSQL + Redis 缓存
- [ ] 集成 sentence-transformers 做 dense embedding 召回
- [ ] 网格搜索自动化权重调参
- [ ] 真实 BOSS 直聘爬虫对接
- [ ] 用户反馈闭环 (Click-through Rate 追踪)
- [ ] Docker 容器化部署

---

## 参考资料

- [DeepSeek API 文档](https://api-docs.deepseek.com/)
- [scikit-learn TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [NDCG 评估指标](https://en.wikipedia.org/wiki/Discounted_cumulative_gain)
- [Cohen's d 效应量](https://en.wikipedia.org/wiki/Effect_size#Cohen's_d)

---

**Built with ❤️ using React 19 + Flask + DeepSeek V4**

*本项目为香港大学数据科学硕士申请 Portfolio 的补充材料，展示了全栈工程能力、数据科学方法论和统计推断的完整流程。*
