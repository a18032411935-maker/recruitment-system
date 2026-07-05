import React from 'react'
import { Row, Col, Card, Tag, Divider, Timeline, Descriptions, Statistic, Alert } from 'antd'
import {
  DesktopOutlined, ApiOutlined, AppstoreOutlined, CloudServerOutlined,
  DatabaseOutlined, ThunderboltOutlined, ExperimentOutlined,
  SafetyCertificateOutlined, ToolOutlined, NodeIndexOutlined,
  DeploymentUnitOutlined, GithubOutlined, CodeOutlined, BranchesOutlined,
  ClusterOutlined, SettingOutlined, BugOutlined, FundOutlined,
  RadarChartOutlined, TableOutlined, LinkOutlined,
} from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

// ==================== 架构层定义 ====================
const LAYERS = [
  {
    id: 'frontend',
    title: '前端展示层',
    icon: <DesktopOutlined />,
    color: '#1677ff',
    gradient: 'linear-gradient(135deg, #e6f4ff 0%, #bae0ff 100%)',
    borderColor: '#1677ff',
    modules: [
      { name: 'React 19', desc: '组件化UI框架，Hooks + 函数组件', tech: '前端框架' },
      { name: 'Ant Design 6', desc: '企业级 UI 组件库，Pro Layout', tech: 'UI库' },
      { name: 'ECharts 6', desc: '交互式图表（柱状图/饼图/箱线图/热力图）', tech: '可视化' },
      { name: 'React Router 7', desc: 'SPA 路由管理，嵌套路由', tech: '路由' },
      { name: 'Vite 8', desc: '构建工具，HMR 热更新 + Rolldown 打包', tech: '构建' },
    ],
  },
  {
    id: 'gateway',
    title: 'API 网关层',
    icon: <ApiOutlined />,
    color: '#52c41a',
    gradient: 'linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%)',
    borderColor: '#52c41a',
    modules: [
      { name: 'Vite Proxy', desc: '开发代理 /api → Flask:5000', tech: '代理' },
      { name: 'Flask', desc: 'Python 轻量 Web 框架，Blueprint 模块化', tech: 'Web框架' },
      { name: 'Flask-CORS', desc: '跨域资源共享，支持前端独立部署', tech: '中间件' },
      { name: 'SSE Stream', desc: 'Server-Sent Events 流式响应（AI对话）', tech: '流式' },
    ],
  },
  {
    id: 'service',
    title: '业务服务层',
    icon: <AppstoreOutlined />,
    color: '#fa8c16',
    gradient: 'linear-gradient(135deg, #fff7e6 0%, #ffe7ba 100%)',
    borderColor: '#fa8c16',
    modules: [
      { name: 'RAGService', desc: '实体识别 → SQL检索 → 统计聚合 → 上下文构建', tech: 'AI检索增强' },
      { name: 'RecommendationEngine', desc: 'TF-IDF + 余弦相似度 + 5维加权评分', tech: '推荐算法' },
      { name: 'AnalysisService', desc: '薪资/城市/技能/学历多维聚合统计', tech: '数据分析' },
      { name: 'InsightsService', desc: '自动生成8项研究发现 + 结论文本', tech: '洞察生成' },
      { name: 'DataCleaning', desc: '异常值过滤、薪资标准化、城市/学历映射', tech: '数据质量' },
      { name: 'BossScraper', desc: 'BOSS直聘爬虫框架（预留真实采集接口）', tech: '数据采集' },
    ],
  },
  {
    id: 'ai',
    title: 'AI 模型层',
    icon: <ThunderboltOutlined />,
    color: '#722ed1',
    gradient: 'linear-gradient(135deg, #f9f0ff 0%, #efdbff 100%)',
    borderColor: '#722ed1',
    modules: [
      { name: 'DeepSeek V4', desc: '深度求索大模型 API (deepseek-v4-flash)', tech: 'LLM' },
      { name: 'scikit-learn', desc: 'TF-IDF 向量化 + 余弦相似度计算', tech: 'ML库' },
      { name: 'jieba', desc: '中文分词 + 自定义技能词典 100+ 词', tech: 'NLP' },
      { name: 'NumPy', desc: '向量矩阵运算，推荐算法底层依赖', tech: '数值计算' },
    ],
  },
  {
    id: 'data',
    title: '数据持久层',
    icon: <DatabaseOutlined />,
    color: '#eb2f96',
    gradient: 'linear-gradient(135deg, #fff0f6 0%, #ffd6e7 100%)',
    borderColor: '#eb2f96',
    modules: [
      { name: 'SQLite', desc: '轻量级关系型数据库，零配置', tech: '数据库' },
      { name: 'SQLAlchemy', desc: 'Python ORM，Model 定义 + 查询构建', tech: 'ORM' },
      { name: 'Flask-Migrate', desc: '数据库迁移管理（预留）', tech: '迁移' },
    ],
  },
]

// ==================== 数据管道阶段定义 ====================
const PIPELINE_STAGES = [
  {
    id: 'collect',
    title: '数据采集',
    icon: <BugOutlined />,
    color: '#1677ff',
    items: ['BOSS直聘爬虫', '种子数据生成器', '500+ AI岗位', '多城市/多行业'],
  },
  {
    id: 'clean',
    title: '数据清洗',
    icon: <SafetyCertificateOutlined />,
    color: '#52c41a',
    items: ['薪资异常值过滤', '城市名称标准化', '学历/经验映射', '技能标签关联入库'],
  },
  {
    id: 'analyze',
    title: '数据分析',
    icon: <ExperimentOutlined />,
    color: '#fa8c16',
    items: ['薪资区间分布', '城市就业热度', '学历需求占比', '技能共现分析'],
  },
  {
    id: 'visualize',
    title: '可视化展示',
    icon: <FundOutlined />,
    color: '#722ed1',
    items: ['ECharts 图表', '排名表格', '箱线图', '环形/玫瑰图'],
  },
  {
    id: 'ai_qa',
    title: 'AI 问答',
    icon: <ThunderboltOutlined />,
    color: '#eb2f96',
    items: ['RAG 实体提取', '数据库检索', '上下文注入', 'DeepSeek 生成'],
  },
  {
    id: 'recommend',
    title: '岗位推荐',
    icon: <RadarChartOutlined />,
    color: '#13c2c2',
    items: ['画像特征提取', 'TF-IDF 技能向量', '5维加权评分', '匹配度拆解'],
  },
]

export default function SystemArchitecturePage() {
  // ====== 数据流管道 Sankey 图 ======
  const sankeyOption = {
    title: {
      text: '数据流转全景图',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' },
    },
    tooltip: { trigger: 'item', triggerOn: 'mousemove' },
    series: [{
      type: 'sankey',
      layout: 'none',
      layoutIterations: 0,
      emphasis: { focus: 'adjacency' },
      nodeAlign: 'left',
      data: [
        { name: 'BOSS直聘', itemStyle: { color: '#1677ff' } },
        { name: '种子数据生成', itemStyle: { color: '#69b1ff' } },
        { name: '薪资过滤', itemStyle: { color: '#52c41a' } },
        { name: '城市标准化', itemStyle: { color: '#73d13d' } },
        { name: '技能关联', itemStyle: { color: '#95de64' } },
        { name: 'Job表', itemStyle: { color: '#fa8c16' } },
        { name: 'Skill表', itemStyle: { color: '#ffc069' } },
        { name: 'UserProfile表', itemStyle: { color: '#ffd591' } },
        { name: '薪资分析', itemStyle: { color: '#722ed1' } },
        { name: '学历分析', itemStyle: { color: '#9254de' } },
        { name: '城市热度', itemStyle: { color: '#b37feb' } },
        { name: '技能分析', itemStyle: { color: '#d3adf7' } },
        { name: 'Dashboard渲染', itemStyle: { color: '#eb2f96' } },
        { name: 'Insights页面', itemStyle: { color: '#f759ab' } },
        { name: 'RAG检索', itemStyle: { color: '#13c2c2' } },
        { name: 'DeepSeek API', itemStyle: { color: '#36cfc9' } },
        { name: 'AI回答', itemStyle: { color: '#5cdbd3' } },
        { name: 'TF-IDF转换', itemStyle: { color: '#f5222d' } },
        { name: '5维评分', itemStyle: { color: '#ff4d4f' } },
        { name: '推荐结果', itemStyle: { color: '#ff7a45' } },
      ],
      links: [
        // 采集 → 清洗
        { source: 'BOSS直聘', target: '薪资过滤', value: 3 },
        { source: 'BOSS直聘', target: '城市标准化', value: 3 },
        { source: '种子数据生成', target: '薪资过滤', value: 5 },
        { source: '种子数据生成', target: '城市标准化', value: 5 },
        // 清洗 → 入库
        { source: '薪资过滤', target: 'Job表', value: 8 },
        { source: '城市标准化', target: 'Job表', value: 8 },
        { source: '技能关联', target: 'Skill表', value: 6 },
        { source: 'Job表', target: 'Skill表', value: 4 },
        // 入库 → 分析
        { source: 'Job表', target: '薪资分析', value: 4 },
        { source: 'Job表', target: '学历分析', value: 3 },
        { source: 'Job表', target: '城市热度', value: 3 },
        { source: 'Skill表', target: '技能分析', value: 4 },
        // 分析 → 展示
        { source: '薪资分析', target: 'Dashboard渲染', value: 4 },
        { source: '学历分析', target: 'Dashboard渲染', value: 3 },
        { source: '城市热度', target: 'Dashboard渲染', value: 3 },
        { source: '技能分析', target: 'Dashboard渲染', value: 4 },
        { source: 'Job表', target: 'Insights页面', value: 5 },
        { source: 'Skill表', target: 'Insights页面', value: 3 },
        // RAG
        { source: 'Job表', target: 'RAG检索', value: 5 },
        { source: 'Skill表', target: 'RAG检索', value: 3 },
        { source: 'RAG检索', target: 'DeepSeek API', value: 8 },
        { source: 'DeepSeek API', target: 'AI回答', value: 8 },
        // 推荐
        { source: 'Job表', target: 'TF-IDF转换', value: 5 },
        { source: 'UserProfile表', target: 'TF-IDF转换', value: 3 },
        { source: 'TF-IDF转换', target: '5维评分', value: 8 },
        { source: '5维评分', target: '推荐结果', value: 8 },
      ],
      label: { fontSize: 10 },
      lineStyle: { color: 'gradient', curveness: 0.5, opacity: 0.3 },
    }],
  }

  // ====== 技术栈树图 ======
  const treeOption = {
    title: {
      text: '技术栈依赖关系',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' },
    },
    tooltip: { trigger: 'item', triggerOn: 'mousemove' },
    series: [{
      type: 'tree',
      data: [{
        name: '招聘分析系统',
        symbolSize: 18,
        itemStyle: { color: '#1677ff' },
        children: [
          {
            name: 'React 19',
            symbolSize: 12,
            itemStyle: { color: '#1677ff' },
            children: [
              { name: 'Ant Design 6', symbolSize: 8, itemStyle: { color: '#69b1ff' } },
              { name: 'ECharts 6', symbolSize: 8, itemStyle: { color: '#69b1ff' } },
              { name: 'React Router 7', symbolSize: 8, itemStyle: { color: '#69b1ff' } },
            ],
          },
          {
            name: 'Flask',
            symbolSize: 12,
            itemStyle: { color: '#52c41a' },
            children: [
              { name: 'Blueprint', symbolSize: 8, itemStyle: { color: '#73d13d' } },
              { name: 'Flask-CORS', symbolSize: 8, itemStyle: { color: '#73d13d' } },
              { name: 'SSE Stream', symbolSize: 8, itemStyle: { color: '#73d13d' } },
            ],
          },
          {
            name: 'ML/AI Stack',
            symbolSize: 12,
            itemStyle: { color: '#722ed1' },
            children: [
              { name: 'scikit-learn', symbolSize: 8, itemStyle: { color: '#9254de' } },
              { name: 'jieba', symbolSize: 8, itemStyle: { color: '#9254de' } },
              { name: 'NumPy', symbolSize: 8, itemStyle: { color: '#9254de' } },
              { name: 'DeepSeek API', symbolSize: 8, itemStyle: { color: '#9254de' } },
            ],
          },
          {
            name: 'SQLAlchemy',
            symbolSize: 12,
            itemStyle: { color: '#eb2f96' },
            children: [
              { name: 'SQLite', symbolSize: 8, itemStyle: { color: '#f759ab' } },
              { name: 'ORM Models', symbolSize: 8, itemStyle: { color: '#f759ab' } },
            ],
          },
          {
            name: 'Vite 8',
            symbolSize: 12,
            itemStyle: { color: '#fa8c16' },
            children: [
              { name: 'Rolldown', symbolSize: 8, itemStyle: { color: '#ffc069' } },
              { name: 'HMR', symbolSize: 8, itemStyle: { color: '#ffc069' } },
            ],
          },
        ],
      }],
      top: '5%',
      left: '8%',
      bottom: '5%',
      right: '8%',
      symbol: 'roundRect',
      symbolSize: 8,
      orient: 'LR',
      expandAndCollapse: true,
      initialTreeDepth: 2,
      label: { position: 'left', verticalAlign: 'middle', align: 'right', fontSize: 11 },
      leaves: { label: { position: 'right', verticalAlign: 'middle', align: 'left', fontSize: 9 } },
    }],
  }

  // ====== ER 关系图 ======
  const erOption = {
    title: {
      text: '数据库实体关系图 (ER Diagram)',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' },
    },
    tooltip: {
      formatter: (p) => {
        if (p.dataType === 'edge') return `${p.data.source} → ${p.data.target}`
        return `<strong>${p.name}</strong><br/>${(p.data.columns || []).join('<br/>')}`
      },
    },
    series: [{
      type: 'graph',
      layout: 'force',
      roam: true,
      draggable: true,
      force: { repulsion: 600, edgeLength: [180, 320], gravity: 0.12 },
      edgeSymbol: ['none', 'arrow'],
      edgeSymbolSize: [0, 10],
      lineStyle: { color: '#bbb', curveness: 0.3, width: 1.8 },
      label: { show: true, position: 'inside', fontSize: 12, fontWeight: 'bold', color: '#fff' },
      emphasis: { focus: 'adjacency', scale: 2.5 },
      categories: [
        { name: '核心业务', itemStyle: { color: '#1677ff' }, symbol: 'roundRect', symbolSize: [180, 140] },
        { name: '技能',     itemStyle: { color: '#fa8c16' }, symbol: 'roundRect', symbolSize: [160, 110] },
        { name: '用户',     itemStyle: { color: '#52c41a' }, symbol: 'roundRect', symbolSize: [170, 110] },
        { name: '日志',     itemStyle: { color: '#722ed1' }, symbol: 'roundRect', symbolSize: [160, 90] },
        { name: '关联表',   itemStyle: { color: '#bfbfbf' }, symbol: 'diamond',  symbolSize: [70, 40] },
      ],
      data: [
        {
          name: 'jobs\n岗位表',
          category: 0,
          symbolSize: [190, 160],
          columns: [
            'PK  id          INTEGER',
            '    title        VARCHAR(200)',
            '    company      VARCHAR(200)',
            '    city         VARCHAR(50)',
            '    salary_min   INTEGER',
            '    salary_max   INTEGER',
            '    salary_avg   FLOAT',
            '    experience   VARCHAR(50)',
            '    education    VARCHAR(50)',
            '    industry     VARCHAR(100)',
            '    description  TEXT',
            '    requirements TEXT',
            '    created_at   DATETIME',
          ],
        },
        {
          name: 'skills\n技能表',
          category: 1,
          symbolSize: [170, 120],
          columns: [
            'PK  id          INTEGER',
            '    name        VARCHAR(100)',
            '    category    VARCHAR(50)',
            '    frequency   INTEGER',
            '    avg_salary  FLOAT',
          ],
        },
        {
          name: 'job_skills\n岗位-技能关联',
          category: 4,
          columns: [
            'FK  job_id      INTEGER',
            'FK  skill_id    INTEGER',
          ],
        },
        {
          name: 'user_profiles\n用户画像表',
          category: 2,
          symbolSize: [180, 120],
          columns: [
            'PK  id                 INTEGER',
            '    expected_city      VARCHAR(50)',
            '    expected_industry  VARCHAR(100)',
            '    experience         VARCHAR(50)',
            '    education          VARCHAR(50)',
            '    skills             TEXT(JSON)',
            '    expected_salary_min INTEGER',
            '    expected_salary_max INTEGER',
            '    created_at         DATETIME',
          ],
        },
        {
          name: 'chat_history\n聊天记录表',
          category: 3,
          symbolSize: [170, 100],
          columns: [
            'PK  id              INTEGER',
            '    session_id      VARCHAR(64)',
            '    role            VARCHAR(16)',
            '    content         TEXT',
            '    source          VARCHAR(32)',
            '    total_hits      INTEGER',
            '    search_time_ms  INTEGER',
            '    created_at      DATETIME',
          ],
        },
      ],
      links: [
        { source: 'jobs\n岗位表', target: 'job_skills\n岗位-技能关联', label: { show: true, formatter: '1:N' } },
        { source: 'skills\n技能表', target: 'job_skills\n岗位-技能关联', label: { show: true, formatter: '1:N' } },
        { source: 'jobs\n岗位表', target: 'jobs\n岗位表', label: { show: false } }, // placeholder
      ],
    }],
  }

  return (
    <div className="fade-in">
      <Row align="middle" style={{ marginBottom: 24 }}>
        <Col>
          <h3 className="page-title" style={{ margin: 0 }}>
            <SettingOutlined style={{ marginRight: 8, color: '#722ed1' }} />
            系统架构
          </h3>
        </Col>
        <Col>
          <Tag color="purple" style={{ marginLeft: 12, fontSize: 13, padding: '2px 12px' }}>
            React 19 + Flask + DeepSeek V4 + SQLite
          </Tag>
        </Col>
      </Row>

      {/* ================================================================ */}
      {/* 一、分层架构图 */}
      {/* ================================================================ */}
      <Card
        title={
          <span>
            <ClusterOutlined style={{ marginRight: 8, color: '#1677ff' }} />
            系统分层架构
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        <div style={{ padding: '0 20px' }}>
          {LAYERS.map((layer, idx) => (
            <div key={layer.id}>
              {/* 层间连接箭头 */}
              {idx > 0 && (
                <div style={{ textAlign: 'center', padding: '6px 0' }}>
                  <div style={{
                    display: 'inline-block',
                    padding: '2px 16px',
                    borderRadius: 10,
                    background: '#f5f5f5',
                    fontSize: 11,
                    color: '#999',
                  }}>
                    ▼ REST / JSON / SQL ▼
                  </div>
                </div>
              )}

              {/* 层卡片 */}
              <Card
                size="small"
                style={{
                  background: layer.gradient,
                  borderColor: layer.borderColor,
                  borderWidth: 2,
                }}
                title={
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span style={{ fontSize: 22, color: layer.color }}>{layer.icon}</span>
                    <span style={{ fontSize: 15, fontWeight: 700, color: layer.color }}>
                      {layer.title}
                    </span>
                    <Tag color={layer.color === '#1677ff' ? 'blue' :
                              layer.color === '#52c41a' ? 'green' :
                              layer.color === '#fa8c16' ? 'orange' :
                              layer.color === '#722ed1' ? 'purple' : 'magenta'}>
                      Layer {idx + 1}
                    </Tag>
                  </div>
                }
              >
                <Row gutter={[12, 12]}>
                  {layer.modules.map(mod => (
                    <Col xs={24} sm={12} md={Math.floor(24 / layer.modules.length) === 0 ? 24 : Math.max(6, Math.floor(24 / layer.modules.length))} key={mod.name}>
                      <div style={{
                        padding: '10px 14px',
                        background: '#fff',
                        borderRadius: 8,
                        border: `1px solid ${layer.borderColor}33`,
                        height: '100%',
                      }}>
                        <div style={{ fontWeight: 700, fontSize: 13, color: layer.color, marginBottom: 4 }}>
                          {mod.name}
                        </div>
                        <div style={{ fontSize: 11, color: '#666', lineHeight: 1.6 }}>
                          {mod.desc}
                        </div>
                        <Tag style={{ marginTop: 6, fontSize: 10 }}>{mod.tech}</Tag>
                      </div>
                    </Col>
                  ))}
                </Row>
              </Card>
            </div>
          ))}
        </div>
      </Card>

      {/* ================================================================ */}
      {/* 二、数据管道流水线 */}
      {/* ================================================================ */}
      <Card
        title={
          <span>
            <NodeIndexOutlined style={{ marginRight: 8, color: '#52c41a' }} />
            数据处理管道
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[12, 12]}>
          {PIPELINE_STAGES.map((stage, idx) => (
            <Col xs={24} sm={12} md={4} key={stage.id}>
              <Card
                size="small"
                style={{
                  height: '100%',
                  borderTop: `4px solid ${stage.color}`,
                }}
                title={
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span style={{
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      width: 28, height: 28, borderRadius: '50%',
                      background: stage.color, color: '#fff', fontSize: 14,
                    }}>
                      {idx + 1}
                    </span>
                    <span style={{ fontSize: 13, color: stage.color, fontWeight: 700 }}>
                      {stage.title}
                    </span>
                  </div>
                }
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {stage.items.map((item, i) => (
                    <div key={i} style={{
                      fontSize: 11, color: '#555',
                      padding: '3px 8px', background: '#fafafa',
                      borderRadius: 4, border: '1px solid #f0f0f0',
                    }}>
                      {stage.icon} {item}
                    </div>
                  ))}
                </div>
              </Card>
            </Col>
          ))}
        </Row>

        {/* 管道流程图 */}
        <Divider style={{ margin: '20px 0' }}>
          <Tag color="blue" style={{ fontSize: 12 }}>数据流转 Sankey 图</Tag>
        </Divider>
        <ReactECharts option={sankeyOption} style={{ height: 450 }} />
      </Card>

      {/* ================================================================ */}
      {/* 三、数据库 ER 图 */}
      {/* ================================================================ */}
      <Card
        title={
          <span>
            <TableOutlined style={{ marginRight: 8, color: '#eb2f96' }} />
            数据库 ER 图 (Entity-Relationship Diagram)
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[16, 16]}>
          {/* ER 图 */}
          <Col xs={24} lg={16}>
            <ReactECharts option={erOption} style={{ height: 550 }} />
          </Col>
          {/* 表结构清单 */}
          <Col xs={24} lg={8}>
            <Card size="small" title="表结构清单" style={{ marginBottom: 12, background: '#f6ffed', border: '1px solid #b7eb8f' }}>
              {[
                { name: 'jobs', label: '岗位表', cnt: '13列', pk: 'id', desc: '核心业务表，存储AI/数据方向岗位', icon: '📋' },
                { name: 'skills', label: '技能表', cnt: '5列', pk: 'id', desc: '技能词典，与岗位多对多关联', icon: '🏷️' },
                { name: 'job_skills', label: '岗位-技能关联表', cnt: '2列', pk: '联合PK(job_id,skill_id)', desc: '多对多中间表', icon: '🔗' },
                { name: 'user_profiles', label: '用户画像表', cnt: '9列', pk: 'id', desc: '存储用户求职偏好和技能', icon: '👤' },
                { name: 'chat_history', label: '聊天记录表', cnt: '8列', pk: 'id', desc: 'RAG对话历史 + 检索元数据', icon: '💬' },
              ].map(t => (
                <div key={t.name} style={{
                  padding: '8px 10px', marginBottom: 8, background: '#fff', borderRadius: 6,
                  border: '1px solid #f0f0f0',
                }}>
                  <div style={{ fontWeight: 700, fontSize: 13 }}>
                    <Tag color="blue">{t.icon}</Tag> {t.label}
                    <span style={{ fontSize: 10, color: '#999', marginLeft: 8 }}>{t.name}</span>
                  </div>
                  <div style={{ fontSize: 11, color: '#666', marginTop: 4, lineHeight: 1.8 }}>
                    <Tag color="green">列数: {t.cnt}</Tag>
                    <Tag color="orange">PK: {t.pk}</Tag>
                  </div>
                  <div style={{ fontSize: 11, color: '#888', marginTop: 2 }}>{t.desc}</div>
                </div>
              ))}
            </Card>

            <Card size="small" title="关系说明" style={{ background: '#fff7e6', border: '1px solid #ffd591' }}>
              <div style={{ fontSize: 12, lineHeight: 2.2, color: '#555' }}>
                <div><Tag color="red">1:N</Tag> jobs ←→ job_skills（一个岗位关联多个技能）</div>
                <div><Tag color="red">N:1</Tag> job_skills → skills（一个技能被多个岗位需要）</div>
                <div><Tag color="cyan">独立</Tag> user_profiles（推荐输入，不与岗位直接关联）</div>
                <div><Tag color="purple">独立</Tag> chat_history（按 session_id 聚合，记录每次 RAG 检索元数据）</div>
              </div>
            </Card>
          </Col>
        </Row>
      </Card>

      {/* ================================================================ */}
      {/* 四、技术栈依赖树 + 项目统计 */}
      {/* ================================================================ */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={14}>
          <Card
            title={
              <span>
                <BranchesOutlined style={{ marginRight: 8, color: '#722ed1' }} />
                技术栈依赖树
              </span>
            }
          >
            <ReactECharts option={treeOption} style={{ height: 420 }} />
          </Card>
        </Col>

        <Col xs={24} lg={10}>
          <Card
            title={
              <span>
                <CodeOutlined style={{ marginRight: 8, color: '#eb2f96' }} />
                项目技术指标
              </span>
            }
          >
            <Row gutter={[12, 16]}>
              <Col span={12}>
                <Statistic
                  title="后端代码行数"
                  value={2100}
                  prefix={<CodeOutlined />}
                  suffix="+"
                  valueStyle={{ color: '#1677ff' }}
                />
                <div style={{ fontSize: 10, color: '#999', marginTop: 4 }}>
                  Python · Flask · 6 个Blueprint
                </div>
              </Col>
              <Col span={12}>
                <Statistic
                  title="前端代码行数"
                  value={4800}
                  prefix={<DesktopOutlined />}
                  suffix="+"
                  valueStyle={{ color: '#52c41a' }}
                />
                <div style={{ fontSize: 10, color: '#999', marginTop: 4 }}>
                  React · 10 个页面 · ECharts
                </div>
              </Col>
              <Col span={12}>
                <Statistic
                  title="API 端点"
                  value={16}
                  prefix={<ApiOutlined />}
                  suffix="个"
                  valueStyle={{ color: '#fa8c16' }}
                />
                <div style={{ fontSize: 10, color: '#999', marginTop: 4 }}>
                  RESTful · JSON · SSE
                </div>
              </Col>
              <Col span={12}>
                <Statistic
                  title="数据模型"
                  value={5}
                  prefix={<DatabaseOutlined />}
                  suffix="表"
                  valueStyle={{ color: '#722ed1' }}
                />
                <div style={{ fontSize: 10, color: '#999', marginTop: 4 }}>
                  Job · Skill · User · Chat · job_skills
                </div>
              </Col>
            </Row>

            <Divider style={{ margin: '16px 0' }}>
              <Tag color="purple" style={{ fontSize: 11 }}>关键技术决策</Tag>
            </Divider>

            <Timeline
              items={[
                {
                  color: 'blue',
                  children: (
                    <div>
                      <strong>Web 框架选型：Flask</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        轻量级，适合数据密集型API；避免 Django 的过重 ORM 约束
                      </div>
                    </div>
                  ),
                },
                {
                  color: 'green',
                  children: (
                    <div>
                      <strong>前端：React 19 + Ant Design 6</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        函数组件 + Hooks，Ant Design 6 提供企业级 UI 组件开箱即用
                      </div>
                    </div>
                  ),
                },
                {
                  color: 'orange',
                  children: (
                    <div>
                      <strong>AI 模型：DeepSeek V4 Flash</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        高性价比LLM，1M上下文窗口，支持RAG长文本注入
                      </div>
                    </div>
                  ),
                },
                {
                  color: 'purple',
                  children: (
                    <div>
                      <strong>推荐算法：TF-IDF + 5维加权</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        scikit-learn TF-IDF 文本向量化 + 经验/学历/城市/薪资显式特征
                      </div>
                    </div>
                  ),
                },
                {
                  color: 'red',
                  children: (
                    <div>
                      <strong>数据库：SQLite → PostgreSQL</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        开发环境 SQLite 零配置启动；生产环境可无缝迁移 PostgreSQL
                      </div>
                    </div>
                  ),
                },
                {
                  color: 'cyan',
                  children: (
                    <div>
                      <strong>图表：ECharts 6</strong>
                      <div style={{ fontSize: 11, color: '#999' }}>
                        支持箱线图(Boxplot)、桑基图(Sankey)、树图(Tree)、热力图等复杂图表类型
                      </div>
                    </div>
                  ),
                },
              ]}
            />
          </Card>
        </Col>
      </Row>

      {/* ================================================================ */}
      {/* 五、项目文件结构 */}
      {/* ================================================================ */}
      <Row gutter={[16, 16]}>
        <Col xs={24} md={12}>
          <Card
            title={<span><CodeOutlined style={{ marginRight: 8, color: '#1677ff' }} />后端目录结构</span>}
            size="small"
          >
            <pre style={{
              fontSize: 11, lineHeight: 1.7, background: '#1e1e1e', color: '#d4d4d4',
              padding: '12px 16px', borderRadius: 8, overflow: 'auto', margin: 0,
              fontFamily: 'Consolas, Monaco, monospace',
            }}>
{`backend/
├── app.py                 # Flask 应用入口
├── config.py              # 配置（DB/AI Key/权重）
├── seed_data.py           # AI岗位种子数据生成
├── api/
│   ├── job_routes.py      # /api/jobs
│   ├── analysis_routes.py # /api/analysis
│   ├── recommend_routes.py# /api/recommend
│   └── ai_routes.py       # /api/ai
├── models/
│   ├── job.py             # Job 模型
│   ├── skill.py           # Skill 模型
│   ├── user.py            # UserProfile 模型
│   └── chat.py            # ChatHistory 模型
├── services/
│   ├── analysis_service.py  # 数据分析
│   ├── recommendation.py    # 推荐引擎
│   ├── ai_qa.py             # AI 对话 (RAG)
│   ├── rag_service.py       # RAG 检索
│   ├── insights_service.py  # 研究发现
│   └── data_cleaning.py     # 数据清洗
├── scrapers/
│   └── boss_scraper.py      # BOSS爬虫框架
└── utils/
    └── text_processor.py    # jieba + 技能提取`}
            </pre>
          </Card>
        </Col>
        <Col xs={24} md={12}>
          <Card
            title={<span><DesktopOutlined style={{ marginRight: 8, color: '#52c41a' }} />前端目录结构</span>}
            size="small"
          >
            <pre style={{
              fontSize: 11, lineHeight: 1.7, background: '#1e1e1e', color: '#d4d4d4',
              padding: '12px 16px', borderRadius: 8, overflow: 'auto', margin: 0,
              fontFamily: 'Consolas, Monaco, monospace',
            }}>
{`frontend/
├── index.html             # Vite 入口 HTML
├── vite.config.js         # Vite 配置 + /api 代理
├── package.json           # 依赖管理
└── src/
    ├── main.jsx           # React 入口
    ├── App.jsx            # 路由配置
    ├── services/
    │   └── api.js         # API 请求客户端
    ├── components/
    │   └── Layout/
    │       └── AppLayout.jsx  # 全局布局
    └── pages/
        ├── DashboardPage.jsx        # 数据概览
        ├── InsightsPage.jsx         # 研究发现
        ├── MarketAnalysisPage.jsx   # 招聘市场分析
        ├── SalaryAnalysisPage.jsx   # 薪资分析
        ├── SkillAnalysisPage.jsx    # 技能热度
        ├── RecommendPage.jsx        # 岗位推荐
        ├── AIQAPage.jsx             # AI 职业顾问
        ├── JobListPage.jsx          # 岗位数据库
        └── SystemArchitecturePage.jsx # 系统架构`}
            </pre>
          </Card>
        </Col>
      </Row>

      {/* 部署架构说明 */}
      <Alert
        message="部署架构"
        description={
          <div style={{ fontSize: 12, lineHeight: 2 }}>
            <strong>开发环境：</strong>前端 Vite Dev Server (:3000) ─代理→ 后端 Flask (:5000) ─直连→ SQLite (recruitment.db)
            <br />
            <strong>生产部署建议：</strong>React 静态资源 → Nginx → 反向代理 → Gunicorn + Flask → PostgreSQL
            <br />
            <strong>AI 服务：</strong>DeepSeek API (api.deepseek.com) 通过 HTTPS 调用，API Key 通过环境变量注入
          </div>
        }
        type="info"
        showIcon
        style={{ marginTop: 16 }}
      />
    </div>
  )
}
