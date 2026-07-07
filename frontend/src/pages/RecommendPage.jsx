import React, { useState } from 'react'
import { Row, Col, Card, Form, Select, Input, InputNumber, Button, List, Tag, Spin, message, Steps, Progress, Divider, Tooltip, Statistic, Radio } from 'antd'
import {
  SearchOutlined, TrophyOutlined, EnvironmentOutlined, DollarOutlined, BookOutlined,
  ClockCircleOutlined, CodeOutlined, CalculatorOutlined, InfoCircleOutlined,
  FundOutlined, ThunderboltOutlined,
} from '@ant-design/icons'
import { recommendAPI } from '../services/api'

const { Option } = Select

const CITIES = ['北京', '上海', '深圳', '广州', '杭州', '成都', '武汉', '南京', '西安', '长沙', '重庆', '苏州']
const INDUSTRIES = ['人工智能/机器学习', '大模型/生成式AI', '大数据/数据科学', 'AI基础设施/云原生']
const EXPERIENCES = ['应届生', '1-3年', '3-5年', '5-10年', '10年以上']
const EDUCATIONS = ['大专', '本科', '硕士', '博士']

const SKILL_OPTIONS = [
  'Python', 'SQL', 'C++', 'Go', 'Rust', 'Java', 'Shell',
  'PyTorch', 'TensorFlow', 'Scikit-learn', 'XGBoost', 'JAX',
  'Hugging Face', 'LangChain', 'Transformer', 'BERT', 'GPT',
  'Prompt Engineering', 'RAG', 'LoRA', 'RLHF',
  'Spark', 'Flink', 'Kafka', 'Hadoop', 'Hive', 'Airflow',
  'Docker', 'Kubernetes', 'AWS SageMaker', '阿里云PAI',
  'MySQL', 'PostgreSQL', 'Redis', 'Elasticsearch', 'Milvus',
  'Linux', 'Git', 'CUDA', 'MLflow', 'Kubeflow',
  'Pandas', 'NumPy', 'Matplotlib', 'A/B测试', '特征工程',
]

const DIMENSION_CONFIG = {
  skill:      { label: '技能匹配', weight: 0.40, icon: <CodeOutlined />,          color: '#1677ff', barColor: '#1677ff' },
  experience: { label: '经验匹配', weight: 0.20, icon: <ClockCircleOutlined />,    color: '#52c41a', barColor: '#52c41a' },
  education:  { label: '学历匹配', weight: 0.20, icon: <BookOutlined />,          color: '#fa8c16', barColor: '#fa8c16' },
  city:       { label: '城市匹配', weight: 0.10, icon: <EnvironmentOutlined />,   color: '#722ed1', barColor: '#722ed1' },
  salary:     { label: '薪资匹配', weight: 0.10, icon: <DollarOutlined />,         color: '#eb2f96', barColor: '#eb2f96' },
}

export default function RecommendPage() {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState([])
  const [algorithm, setAlgorithm] = useState(null)
  const [currentStep, setCurrentStep] = useState(0)
  const [method, setMethod] = useState('embedding')  // 'tfidf' | 'embedding'

  const onFinish = async (values) => {
    try {
      setLoading(true)
      setResults([])
      setAlgorithm(null)

      const data = await recommendAPI.recommend({
        ...values,
        expected_salary_min: values.expected_salary_min || 0,
        expected_salary_max: values.expected_salary_max || 0,
        method,
      })
      setResults(data.recommendations || [])
      setAlgorithm(data.algorithm || null)
      setCurrentStep(1)
      message.success(`为您推荐了 ${data.total} 个匹配岗位`)
    } catch (err) {
      message.error('推荐失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score) => {
    if (score >= 80) return '#52c41a'
    if (score >= 60) return '#1677ff'
    if (score >= 40) return '#fa8c16'
    return '#d9d9d9'
  }

  const getScoreLevel = (score) => {
    if (score >= 80) return '高度匹配'
    if (score >= 60) return '较匹配'
    if (score >= 40) return '一般匹配'
    return '低匹配'
  }

  // 计算加权分项贡献值 = 分项得分 × 分项权重
  const computeContribution = (dimScore, weight) => {
    return (dimScore / 100) * weight * 100
  }

  // 格式化百分比
  const toPct = (v) => Math.round(v)

  return (
    <div className="fade-in">
      <h3 className="page-title">智能岗位推荐</h3>

      <Steps
        current={currentStep}
        items={[
          { title: '填写求职画像', icon: <SearchOutlined /> },
          { title: '查看推荐结果', icon: <TrophyOutlined /> },
        ]}
        style={{ marginBottom: 24, maxWidth: 500 }}
      />

      <Row gutter={24} style={{ height: 'calc(100vh - 200px)' }}>
        {/* ==================== 左侧：画像表单 ==================== */}
        <Col xs={24} md={8} lg={7} style={{ height: '100%' }}>
          <Card
            title="📝 求职画像"
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
            styles={{ body: { flex: 1, overflow: 'auto', padding: '16px 24px' } }}
          >
            <Form form={form} layout="vertical" onFinish={onFinish}>
              <Form.Item name="expected_city" label="期望城市">
                <Select placeholder="选择期望工作城市" showSearch allowClear>
                  {CITIES.map(c => <Option key={c} value={c}>{c}</Option>)}
                </Select>
              </Form.Item>

              <Form.Item name="expected_industry" label="期望行业">
                <Select placeholder="选择期望行业" allowClear>
                  {INDUSTRIES.map(i => <Option key={i} value={i}>{i}</Option>)}
                </Select>
              </Form.Item>

              <Form.Item name="experience" label="工作经验">
                <Select placeholder="选择工作经验">
                  {EXPERIENCES.map(e => <Option key={e} value={e}>{e}</Option>)}
                </Select>
              </Form.Item>

              <Form.Item name="education" label="最高学历">
                <Select placeholder="选择最高学历">
                  {EDUCATIONS.map(e => <Option key={e} value={e}>{e}</Option>)}
                </Select>
              </Form.Item>

              <Form.Item label="期望薪资范围 (K/月)">
                <Form.Item name="expected_salary_min" style={{ display: 'inline-block', width: 'calc(50% - 12px)', marginBottom: 0 }}>
                  <InputNumber placeholder="最低" min={1} max={200} style={{ width: '100%' }} />
                </Form.Item>
                <span style={{ display: 'inline-block', width: 24, textAlign: 'center', color: '#999' }}>—</span>
                <Form.Item name="expected_salary_max" style={{ display: 'inline-block', width: 'calc(50% - 12px)', marginBottom: 0 }}>
                  <InputNumber placeholder="最高" min={2} max={300} style={{ width: '100%' }} />
                </Form.Item>
              </Form.Item>

              <Form.Item name="skills" label="技能标签（可多选）">
                <Select mode="multiple" placeholder="选择您掌握的技能" showSearch allowClear
                  maxTagCount={8}
                >
                  {SKILL_OPTIONS.map(s => <Option key={s} value={s}>{s}</Option>)}
                </Select>
              </Form.Item>

              <Form.Item label="推荐算法" style={{ marginBottom: 12 }}>
                <Radio.Group
                  value={method}
                  onChange={e => setMethod(e.target.value)}
                  optionType="button"
                  buttonStyle="solid"
                  size="small"
                  style={{ width: '100%' }}
                >
                  <Radio.Button value="embedding" style={{ width: '50%', textAlign: 'center' }}>
                    <ThunderboltOutlined /> BGE Embedding
                  </Radio.Button>
                  <Radio.Button value="tfidf" style={{ width: '50%', textAlign: 'center' }}>
                    <CodeOutlined /> TF-IDF
                  </Radio.Button>
                </Radio.Group>
              </Form.Item>

              <Form.Item style={{ marginBottom: 0 }}>
                <Button type="primary" htmlType="submit" loading={loading} block size="large">
                  <SearchOutlined /> 开始智能推荐
                </Button>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* ==================== 右侧：推荐结果 ==================== */}
        <Col xs={24} md={16} lg={17} style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
          {loading ? (
            <Card style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ textAlign: 'center', padding: 100 }}>
                <Spin size="large" />
                <p style={{ marginTop: 16, color: '#999' }}>正在分析您的画像并匹配合适岗位...</p>
              </div>
            </Card>
          ) : results.length === 0 ? (
            <Card style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ textAlign: 'center', padding: 100, color: '#999' }}>
                <TrophyOutlined style={{ fontSize: 48, marginBottom: 16 }} />
                <p style={{ fontSize: 16 }}>请填写左侧求职画像，AI 将为您智能推荐匹配岗位</p>
              </div>
            </Card>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%', gap: 16 }}>
              {/* ===== 推荐算法说明卡片 ===== */}
              {algorithm && (
                <Card
                  size="small"
                  style={{ flexShrink: 0, background: 'linear-gradient(135deg, #f6ffed 0%, #e6f7ff 100%)', border: '1px solid #91d5ff' }}
                >
                  <Row align="middle" gutter={[16, 12]}>
                    <Col xs={24} md={7}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <CalculatorOutlined style={{ fontSize: 20, color: '#1677ff' }} />
                        <strong style={{ fontSize: 15 }}>推荐算法公式</strong>
                      </div>
                      <div style={{
                        marginTop: 8, padding: '8px 12px', background: '#fff',
                        borderRadius: 6, border: '1px solid #d9d9d9',
                        fontFamily: 'monospace', fontSize: 12, color: '#333',
                        lineHeight: 1.8, whiteSpace: 'nowrap',
                      }}>
                        score =
                        0.40×技能 + 0.20×经验 + 0.20×学历<br />
                        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ 0.10×城市 + 0.10×薪资
                      </div>
                    </Col>
                    <Col xs={24} md={17}>
                      <Row gutter={[8, 8]}>
                        {['skill', 'experience', 'education', 'city', 'salary'].map(key => {
                          const c = DIMENSION_CONFIG[key]
                          return (
                            <Col xs={24} sm={12} md={key === 'skill' ? 24 : 12} lg={key === 'skill' ? 24 : 12} key={key}>
                              <Tooltip title={key === 'skill' ? 'TF-IDF 语义相似度 + 技能标签交集' :
                                key === 'experience' ? '用户经验年限 vs 岗位要求年限层级匹配' :
                                key === 'education' ? '用户学历是否达到岗位最低学历要求' :
                                key === 'city' ? '城市精确匹配 100%，同区域城市 50%' :
                                '期望薪资与岗位薪资差值越小得分越高'}>
                                <div style={{
                                  display: 'flex', alignItems: 'center', gap: 6,
                                  padding: '4px 8px', background: '#fff', borderRadius: 4,
                                  border: `1px solid ${c.color}33`,
                                }}>
                                  <span style={{ marginRight: 2 }}>{c.icon}</span>
                                  <span style={{ fontSize: 12, fontWeight: 600, width: 48 }}>{c.label}</span>
                                  <Tag color={c.color} style={{ fontSize: 11, marginRight: 0 }}>
                                    权 {c.weight * 100}%
                                  </Tag>
                                  <Progress
                                    percent={c.weight * 100}
                                    size="small"
                                    strokeColor={c.barColor}
                                    trailColor="#f0f0f0"
                                    showInfo={false}
                                    style={{ flex: 1, minWidth: 40 }}
                                  />
                                </div>
                              </Tooltip>
                            </Col>
                          )
                        })}
                      </Row>
                    </Col>
                  </Row>
                </Card>
              )}

              {/* ===== 推荐结果列表 ===== */}
              <Card
                title={<span style={{ fontSize: 15 }}>🎯 推荐结果 — 共匹配 <strong style={{ color: '#1677ff' }}>{results.length}</strong> 个岗位</span>}
                style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}
                styles={{ body: { flex: 1, overflow: 'auto', padding: '16px 24px' } }}
              >
                <List
                  dataSource={results}
                  renderItem={(job, idx) => {
                    const detail = job.match_detail || {}
                    const dims = [
                      { key: 'skill', score: detail.skill_match ?? 0, cfg: DIMENSION_CONFIG.skill },
                      { key: 'experience', score: detail.experience_match ?? 0, cfg: DIMENSION_CONFIG.experience },
                      { key: 'education', score: detail.education_match ?? 0, cfg: DIMENSION_CONFIG.education },
                      { key: 'city', score: detail.city_match ?? 0, cfg: DIMENSION_CONFIG.city },
                      { key: 'salary', score: detail.salary_match ?? 0, cfg: DIMENSION_CONFIG.salary },
                    ]

                    return (
                      <List.Item style={{ padding: '16px 0', borderBottom: '1px solid #f0f0f0' }}>
                        <Card
                          size="small"
                          style={{ width: '100%', border: idx < 3 ? '1px solid #91d5ff' : undefined }}
                          title={
                            <Row justify="space-between" align="middle">
                              <Col>
                                <span style={{ fontSize: 15, fontWeight: 600 }}>
                                  {idx < 3 && (
                                    <Tag color={idx === 0 ? '#f5222d' : idx === 1 ? '#fa8c16' : '#faad14'}
                                      style={{ marginRight: 8, fontWeight: 'bold' }}>
                                      TOP {idx + 1}
                                    </Tag>
                                  )}
                                  {job.title}
                                </span>
                                <span style={{ marginLeft: 12, fontSize: 13, color: '#666' }}>{job.company}</span>
                              </Col>
                              <Col>
                                <Tooltip title={`综合评分: ${job.match_score}% — ${getScoreLevel(job.match_score)}`}>
                                  <Tag color={getScoreColor(job.match_score)}
                                    style={{ fontSize: 15, padding: '3px 12px', fontWeight: 'bold', cursor: 'help' }}>
                                    {job.match_score}% · {getScoreLevel(job.match_score)}
                                  </Tag>
                                </Tooltip>
                              </Col>
                            </Row>
                          }
                        >
                          {/* 基本信息行 */}
                          <Row gutter={8} style={{ marginBottom: 4 }}>
                            <Col><Tag icon={<EnvironmentOutlined />} color="blue">{job.city}</Tag></Col>
                            <Col><Tag icon={<DollarOutlined />} color="green">{job.salary_min}-{job.salary_max}K</Tag></Col>
                            <Col><Tag icon={<BookOutlined />}>{job.experience} | {job.education}</Tag></Col>
                            <Col><Tag>{job.industry}</Tag></Col>
                          </Row>

                          {/* 技能标签 */}
                          <div style={{ marginTop: 4, marginBottom: 10 }}>
                            {(job.skills || []).map(s => (
                              <Tag key={s} color="#f0f5ff" style={{ color: '#1677ff', border: '1px solid #1677ff33' }}>
                                {s}
                              </Tag>
                            ))}
                          </div>

                          {/* ===== 匹配分项拆解 ===== */}
                          <Divider style={{ margin: '8px 0', fontSize: 12, color: '#999' }} orientation="left">
                            <CalculatorOutlined style={{ marginRight: 4 }} />
                            匹配度拆解
                          </Divider>

                          <Row gutter={[12, 4]}>
                            {dims.map(d => {
                              const contribution = computeContribution(d.score, d.cfg.weight)
                              return (
                                <Col xs={12} sm={d.key === 'skill' ? 24 : 12} key={d.key}>
                                  <div style={{
                                    display: 'flex', alignItems: 'center', gap: 6,
                                    padding: '3px 0',
                                  }}>
                                    <span style={{ fontSize: 12, color: d.cfg.color, minWidth: 14 }}>{d.cfg.icon}</span>
                                    <span style={{ fontSize: 12, width: 48, color: '#555' }}>{d.cfg.label}</span>
                                    <Progress
                                      percent={d.score}
                                      size="small"
                                      strokeColor={d.cfg.barColor}
                                      trailColor="#f5f5f5"
                                      style={{ flex: 1, minWidth: 60 }}
                                      format={() => (
                                        <span style={{ fontSize: 11, color: d.cfg.color, fontWeight: 600 }}>
                                          {d.score}%
                                        </span>
                                      )}
                                    />
                                    <Tag color={d.cfg.color} style={{ fontSize: 10, marginRight: 0, minWidth: 42, textAlign: 'center' }}>
                                      = {toPct(contribution)}%
                                    </Tag>
                                  </div>
                                </Col>
                              )
                            })}
                          </Row>

                          {/* 总分公式计算过程 */}
                          <div style={{
                            marginTop: 8, padding: '6px 10px', background: '#fafafa', borderRadius: 4,
                            fontSize: 11, fontFamily: 'monospace', color: '#555',
                            display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 2,
                          }}>
                            <InfoCircleOutlined style={{ color: '#999', marginRight: 4, fontSize: 12 }} />
                            {dims.map((d, i) => (
                              <span key={d.key}>
                                <span style={{ color: d.cfg.color }}>{toPct(d.cfg.weight * 100)}%×{d.score}%</span>
                                {i < dims.length - 1 ? <span style={{ margin: '0 2px' }}>+</span> : null}
                              </span>
                            ))}
                            <span style={{ margin: '0 4px' }}>=</span>
                            <strong style={{ color: '#1677ff', fontSize: 13 }}>
                              {job.match_score}%
                            </strong>
                          </div>
                        </Card>
                      </List.Item>
                    )
                  }}
                />
              </Card>
            </div>
          )}
        </Col>
      </Row>
    </div>
  )
}
