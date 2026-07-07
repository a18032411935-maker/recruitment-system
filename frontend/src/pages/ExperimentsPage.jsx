import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Tag, Spin, message, Statistic, Progress, Table, Collapse, Alert, Descriptions } from 'antd'
import {
  ExperimentOutlined, TrophyOutlined, BulbOutlined, CheckCircleOutlined,
  FundOutlined, BarChartOutlined, AimOutlined, ThunderboltOutlined,
  RiseOutlined, DashboardOutlined, LineChartOutlined,
} from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import { analysisAPI } from '../services/api'

const { Panel } = Collapse

export default function ExperimentsPage() {
  const [loading, setLoading] = useState(true)
  const [evalData, setEvalData] = useState(null)
  const [statData, setStatData] = useState(null)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [evalRes, statRes] = await Promise.all([
        analysisAPI.getEvaluation(10),
        analysisAPI.getStatisticalTests(),
      ])
      setEvalData(evalRes)
      setStatData(statRes)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 120 }}><Spin size="large" tip="正在运行评估实验..." /></div>
  }

  if (!evalData || !statData) return null

  const methods = evalData.methods || {}
  const kValues = evalData.config?.k_values || [5, 10, 20]

  const METHOD_LABELS = {
    bge: 'BGE Embedding + FAISS + Rerank',
    tfidf: 'TF-IDF + 5维加权',
    random: '随机推荐 (Baseline)',
    embedding: 'Sparse Embedding (char n-gram)',
  }
  const METHOD_COLORS = ['#722ed1', '#1677ff', '#bfbfbf', '#52c41a']

  // 方法对比图
  const compareChartOption = {
    title: { text: '推荐方法 Precision@K 对比', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, data: Object.keys(methods).map(k => METHOD_LABELS[k] || k) },
    grid: { left: '3%', right: '4%', top: 50, bottom: 45 },
    xAxis: { type: 'category', data: kValues.map(k => `K=${k}`) },
    yAxis: { type: 'value', name: 'Precision (%)', max: 100 },
    series: Object.entries(methods).map(([key, m], idx) => ({
      name: METHOD_LABELS[key] || key,
      type: 'bar',
      data: kValues.map(k => m[`precision@${k}`] || 0),
      itemStyle: {
        color: METHOD_COLORS[idx % METHOD_COLORS.length],
        borderRadius: [6, 6, 0, 0],
      },
      barWidth: `${Math.min(20, 80 / Object.keys(methods).length)}%`,
      barGap: '10%',
      label: { show: true, position: 'top', fontSize: 10, formatter: '{c}%' },
    })),
  }

  const ndcgChartOption = {
    title: { text: '推荐方法 NDCG@K 对比', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, data: Object.keys(methods) },
    grid: { left: '3%', right: '4%', top: 50, bottom: 40 },
    xAxis: { type: 'category', data: kValues.map(k => `K=${k}`) },
    yAxis: { type: 'value', name: 'NDCG (%)', max: 100 },
    series: Object.entries(methods).map(([key, m], idx) => ({
      name: METHOD_LABELS[key] || key,
      type: 'line',
      data: kValues.map(k => m[`ndcg@${k}`] || 0),
      smooth: true,
      lineStyle: { width: 3 },
      symbol: 'circle',
      symbolSize: 8,
      itemStyle: { color: METHOD_COLORS[idx % METHOD_COLORS.length] },
    })),
  }

  // 方法对比表格
  const compareColumns = [
    { title: '方法', dataIndex: 'name', key: 'name', width: 220, render: (n, r) => (
        <span>
          <Tag color={r.id === 'tfidf' ? 'blue' : r.id === 'random' ? 'default' : 'green'}>{r.id}</Tag>
          {n}
        </span>
      )
    },
    ...kValues.map(k => ({
      title: `Precision@${k}`, dataIndex: `precision@${k}`, key: `p@${k}`, align: 'right',
      render: (v) => <strong>{v}%</strong>,
    })),
    ...kValues.map(k => ({
      title: `NDCG@${k}`, dataIndex: `ndcg@${k}`, key: `n@${k}`, align: 'right',
      render: (v) => <strong>{v}%</strong>,
    })),
    {
      title: 'MRR@10', dataIndex: 'mrr@10', key: 'mrr', align: 'right',
      render: (v) => <Tag color="purple">{v}%</Tag>,
    },
    {
      title: '耗时', dataIndex: 'avg_time_ms', key: 'time', align: 'right',
      render: (v) => <span style={{ fontSize: 11, color: '#999' }}>{v} ms</span>,
    },
  ]

  const compareSource = Object.entries(methods).map(([id, m]) => ({
    id,
    name: METHOD_LABELS[id] || id,
    ...Object.fromEntries(kValues.map(k => [`precision@${k}`, m[`precision@${k}`] || 0])),
    ...Object.fromEntries(kValues.map(k => [`ndcg@${k}`, m[`ndcg@${k}`] || 0])),
    'mrr@10': m['mrr@10'] || 0,
    avg_time_ms: m.avg_time_ms,
  }))

  // 统计检验渲染
  const renderTest = (key, test) => {
    if (!test || test.error) return null
    const isSig = test.significant

    return (
      <Card
        key={key}
        size="small"
        style={{
          marginBottom: 12,
          borderLeft: `4px solid ${isSig ? '#52c41a' : '#fa8c16'}`,
          background: isSig ? '#f6ffed' : '#fffbe6',
        }}
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            {isSig ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> :
                     <BulbOutlined style={{ color: '#fa8c16' }} />}
            <span style={{ fontWeight: 700 }}>{test.test}</span>
            <Tag color={isSig ? 'green' : 'orange'}>
              {isSig ? 'p < 0.05 显著' : '未达显著'}
            </Tag>
          </div>
        }
      >
        <Row gutter={[8, 8]}>
          {test.groups && (
            <Col span={24}>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
                {Object.entries(test.groups).map(([gKey, g]) => (
                  <Card key={gKey} size="small" style={{ background: '#fff', minWidth: 140 }}>
                    <div style={{ fontSize: 11, color: '#999' }}>{g.label}</div>
                    <div style={{ fontSize: 18, fontWeight: 800, color: '#1677ff' }}>
                      {g.mean}K
                    </div>
                    <div style={{ fontSize: 10, color: '#999' }}>
                      n={g.n} · σ={g.std}K
                    </div>
                  </Card>
                ))}
              </div>
            </Col>
          )}
          <Col span={24}>
            <div style={{
              padding: '10px 14px', background: '#fff', borderRadius: 8,
              border: '1px solid #f0f0f0', fontSize: 13, lineHeight: 1.9,
            }}>
              <strong>结论：</strong>{test.conclusion}
            </div>
          </Col>
          {test.statistics && (
            <Col span={24}>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 8 }}>
                {Object.entries(test.statistics).map(([sk, sv]) => {
                  if (sk === 'p_value') return null
                  return <Tag key={sk} style={{ fontSize: 10 }}>{sk}: {sv}</Tag>
                })}
                {test.statistics.p_value && (
                  <Tag color={isSig ? 'green' : 'orange'} style={{ fontWeight: 700 }}>
                    p = {test.statistics.p_value}
                  </Tag>
                )}
              </div>
            </Col>
          )}
        </Row>
      </Card>
    )
  }

  return (
    <div className="fade-in">
      <Row align="middle" style={{ marginBottom: 24 }}>
        <Col>
          <h3 className="page-title" style={{ margin: 0 }}>
            <ExperimentOutlined style={{ marginRight: 8, color: '#722ed1' }} />
            实验评估与统计检验
          </h3>
        </Col>
        <Col>
          <Tag color="purple" style={{ marginLeft: 12, fontSize: 13, padding: '2px 12px' }}>
            Precision · NDCG · MRR · t-test · ANOVA
          </Tag>
        </Col>
      </Row>

      {/* 实验配置摘要 */}
      <Alert
        message="实验配置"
        description={`基于 ${evalData.config?.total_jobs || 0} 条岗位数据，生成 ${evalData.config?.num_profiles || 0} 个测试用户画像，使用留出法（Hold-out）评估三种推荐方法的性能。Ground truth 基于城市/学历/薪资/经验的客观匹配阈值独立标注。`}
        type="info"
        showIcon
        style={{ marginBottom: 24 }}
      />

      {/* ===== 一、推荐算法 A/B 对比实验 ===== */}
      <Card
        title={
          <span>
            <TrophyOutlined style={{ marginRight: 8, color: '#f5222d' }} />
            A/B 对比实验：TF-IDF vs Baseline vs Sparse Embedding
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <ReactECharts option={compareChartOption} style={{ height: 350 }} />
          </Col>
          <Col xs={24} lg={12}>
            <ReactECharts option={ndcgChartOption} style={{ height: 350 }} />
          </Col>
          <Col span={24}>
            <Table
              columns={compareColumns}
              dataSource={compareSource}
              rowKey="id"
              size="small"
              bordered
              pagination={false}
              locale={{ emptyText: '暂无数据' }}
            />
          </Col>
        </Row>

        {/* TF-IDF vs Baseline 提升百分比 */}
        {methods.tfidf && methods.random && (
          <Row gutter={[12, 12]} style={{ marginTop: 16 }}>
            {kValues.map(k => {
              const tfidf_p = methods.tfidf[`precision@${k}`] || 0
              const random_p = methods.random[`precision@${k}`] || 0
              const lift = random_p > 0 ? ((tfidf_p - random_p) / random_p * 100).toFixed(1) : 0
              return (
                <Col xs={24} sm={8} key={k}>
                  <Statistic
                    title={`Precision@${k} 相对提升`}
                    value={lift}
                    suffix="%"
                    prefix={<RiseOutlined />}
                    valueStyle={{ color: lift > 0 ? '#52c41a' : '#ff4d4f' }}
                  />
                  <div style={{ fontSize: 10, color: '#999', marginTop: 4 }}>
                    TF-IDF {tfidf_p}% vs Random {random_p}%
                  </div>
                </Col>
              )
            })}
          </Row>
        )}
      </Card>

      {/* ===== 二、统计假设检验 ===== */}
      <Card
        title={
          <span>
            <LineChartOutlined style={{ marginRight: 8, color: '#1677ff' }} />
            统计假设检验（参数检验 + 效应量 + 事后比较）
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        {statData && Object.entries(statData).map(([key, test]) => renderTest(key, test))}
      </Card>

      {/* ===== 三、实验复现说明 ===== */}
      <Card
        title={
          <span>
            <DashboardOutlined style={{ marginRight: 8, color: '#13c2c2' }} />
            实验可复现性
          </span>
        }
        style={{ marginBottom: 24 }}
      >
        <Descriptions bordered size="small" column={2}>
          <Descriptions.Item label="随机种子">42 (numpy.random + random)</Descriptions.Item>
          <Descriptions.Item label="评估方法">留出法 (Hold-out)</Descriptions.Item>
          <Descriptions.Item label="测试画像数">30</Descriptions.Item>
          <Descriptions.Item label="Ground Truth 标注">独立客观标准（城市30分 + 学历25分 + 薪资25分 + 经验20分，阈值≥60）</Descriptions.Item>
          <Descriptions.Item label="比较方法">{Object.keys(methods).length} 种（TF-IDF / Random / Sparse Embedding）</Descriptions.Item>
          <Descriptions.Item label="评估 K 值">[5, 10, 20]</Descriptions.Item>
          <Descriptions.Item label="统计方法">
            Welch t-test (不假设方差相等) + 单因素 ANOVA + Pearson/Spearman 相关 + Cohen's d 效应量 + Bonferroni 校正
          </Descriptions.Item>
          <Descriptions.Item label="显著性水平">α = 0.05</Descriptions.Item>
        </Descriptions>

        <Alert
          message="复现指南"
          description={
            <div style={{ fontSize: 12, lineHeight: 2 }}>
              1. 启动后端：<code>cd backend && python app.py</code><br />
              2. 调用 API：<code>GET /api/analysis/evaluation?profiles=30</code><br />
              3. 调用 API：<code>GET /api/analysis/statistical-tests</code><br />
              4. Jupyter Notebook：<code>notebooks/01_exploratory_data_analysis.ipynb</code>
            </div>
          }
          type="success"
          showIcon
          style={{ marginTop: 16 }}
        />
      </Card>
    </div>
  )
}
