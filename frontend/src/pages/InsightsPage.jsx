import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Tag, Spin, message, Statistic, Timeline, Progress, Empty, Collapse, Alert } from 'antd'
import {
  TrophyOutlined, EnvironmentOutlined, FireOutlined, DollarOutlined,
  RiseOutlined, AimOutlined, DashboardOutlined, ExperimentOutlined,
  BulbOutlined, FundOutlined, PieChartOutlined,
} from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import { analysisAPI } from '../services/api'

const TAG_COLORS = {
  '城市分布': 'blue', '学历分析': 'purple', '技能分析': 'orange',
  '薪资排行': 'green', '薪资增长': 'cyan', '岗位热度': 'red',
  '城市对比': 'magenta', '技能组合': 'geekblue',
}

const LEVEL_CONFIG = {
  high: { color: '#f5222d', label: '重要发现', icon: <TrophyOutlined /> },
  medium: { color: '#fa8c16', label: '值得关注', icon: <BulbOutlined /> },
  low: { color: '#1677ff', label: '参考信息', icon: <FundOutlined /> },
}

export default function InsightsPage() {
  const [loading, setLoading] = useState(true)
  const [insights, setInsights] = useState([])
  const [summary, setSummary] = useState('')
  const [totalJobs, setTotalJobs] = useState(0)

  useEffect(() => {
    loadInsights()
  }, [])

  const loadInsights = async () => {
    try {
      setLoading(true)
      const data = await analysisAPI.getInsights()
      setInsights(data.insights || [])
      setSummary(data.summary || '')
      setTotalJobs(data.total_jobs || 0)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 120 }}><Spin size="large" /></div>
  }

  if (!insights || insights.length === 0) {
    return (
      <div className="fade-in">
        <h3 className="page-title">研究发现</h3>
        <Card>
          <Empty description="数据库尚无数据，请先采集招聘数据" />
        </Card>
      </div>
    )
  }

  // ---- 渲染单个发现的图表 ----
  const renderChart = (insight) => {
    const { id, data } = insight

    switch (id) {
      // ---- 发现1: 城市集中度 ----
      case 'city_concentration':
        return (
          <ReactECharts option={{
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 60, right: 60, top: 10, bottom: 10 },
            yAxis: {
              type: 'category',
              data: (data.cities || []).slice(0, 8).map(c => c.name).reverse(),
              axisLabel: { fontSize: 11 },
              inverse: true,
            },
            xAxis: { type: 'value', name: '岗位数' },
            series: [{
              data: (data.cities || []).slice(0, 8).map(c => ({
                value: c.count,
                itemStyle: {
                  color: {
                    type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                    colorStops: [
                      { offset: 0, color: '#1677ff' },
                      { offset: 1, color: '#69b1ff' },
                    ],
                  },
                  borderRadius: [0, 6, 6, 0],
                },
              })).reverse(),
              type: 'bar',
              barWidth: '55%',
              label: { show: true, position: 'right', fontSize: 10, formatter: '{c}' },
            }],
          }} style={{ height: 250 }} />
        )

      // ---- 发现2: 学历分布 ----
      case 'education_landscape':
        return (
          <ReactECharts option={{
            tooltip: { trigger: 'item', formatter: '{b}: {c}个 ({d}%)' },
            legend: { bottom: 0 },
            series: [{
              type: 'pie',
              radius: ['50%', '78%'],
              center: ['50%', '45%'],
              data: (data.distribution || []).map((e, i) => ({
                name: e.name,
                value: e.count,
                itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 3 },
              })),
              label: { formatter: '{b}\n{d}%', fontSize: 11 },
              emphasis: { scaleSize: 8 },
            }],
            color: ['#1677ff', '#52c41a', '#fa8c16', '#722ed1', '#ff4d4f'],
          }} style={{ height: 280 }} />
        )

      // ---- 发现3: 技能需求 ----
      case 'skill_demand':
        return (
          <ReactECharts option={{
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 80, right: 40, top: 10, bottom: 10 },
            yAxis: {
              type: 'category',
              data: (data.skills || []).slice(0, 10).map(s => s.name).reverse(),
              axisLabel: { fontSize: 11, fontWeight: 'bold' },
              inverse: true,
            },
            xAxis: { type: 'value', name: '需求频次' },
            series: [{
              data: (data.skills || []).slice(0, 10).map((s, i) => ({
                value: s.frequency,
                itemStyle: {
                  color: {
                    type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                    colorStops: [
                      { offset: 0, color: '#fa8c16' },
                      { offset: 1, color: '#ffc069' },
                    ],
                  },
                  borderRadius: [0, 6, 6, 0],
                },
              })).reverse(),
              type: 'bar',
              barWidth: '60%',
              label: { show: true, position: 'right', fontSize: 10, formatter: '{c}' },
            }],
          }} style={{ height: 300 }} />
        )

      // ---- 发现4: 行业薪资 ----
      case 'top_salary_industries':
        return (
          <ReactECharts option={{
            tooltip: {
              trigger: 'axis',
              formatter: (params) => {
                const p = params[0]
                const d = data.industries.find(i => i.name === p.name)
                return d
                  ? `<strong>${d.name}</strong><br/>均薪: ${d.avg_salary}K<br/>比均线高: ${d.premium_pct}%<br/>岗位数: ${d.job_count}`
                  : p.name
              },
            },
            grid: { left: 80, right: 80, top: 20, bottom: 10 },
            yAxis: {
              type: 'category',
              data: (data.industries || []).map(i => i.name).reverse(),
              axisLabel: { fontSize: 11 },
              inverse: true,
            },
            xAxis: { type: 'value', name: '平均薪资(K/月)' },
            series: [{
              data: (data.industries || []).map((i, idx) => ({
                value: i.avg_salary,
                itemStyle: {
                  color: i.premium_pct > 15 ? '#52c41a' : i.premium_pct > 0 ? '#1677ff' : '#d9d9d9',
                  borderRadius: [0, 6, 6, 0],
                },
              })).reverse(),
              type: 'bar',
              barWidth: '55%',
              label: { show: true, position: 'right', fontSize: 10, formatter: '{c}K' },
              markLine: {
                silent: true,
                data: [{ xAxis: data.overall_avg, label: { formatter: `均线 ${data.overall_avg}K` } }],
                lineStyle: { color: '#ff4d4f', type: 'dashed' },
              },
            }],
          }} style={{ height: 280 }} />
        )

      // ---- 发现5: 经验薪资 ----
      case 'experience_salary':
        return (
          <ReactECharts option={{
            tooltip: { trigger: 'axis' },
            grid: { left: '3%', right: '8%', top: 20, bottom: 10 },
            xAxis: {
              type: 'category',
              data: (data.levels || []).map(l => l.name),
              axisLabel: { fontSize: 11 },
            },
            yAxis: { type: 'value', name: '平均薪资(K)' },
            series: [{
              data: (data.levels || []).map((l, i) => ({
                value: l.avg_salary,
                itemStyle: {
                  color: {
                    type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
                    colorStops: [
                      { offset: 0, color: '#722ed1' },
                      { offset: 1, color: '#d3adf7' },
                    ],
                  },
                  borderRadius: [6, 6, 0, 0],
                },
              })),
              type: 'bar',
              barWidth: '45%',
              label: { show: true, position: 'top', fontSize: 11, formatter: '{c}K' },
            }],
          }} style={{ height: 280 }} />
        )

      // ---- 发现6: 最紧缺岗位 ----
      case 'most_demanded_jobs':
        return (
          <ReactECharts option={{
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            grid: { left: 90, right: 80, top: 10, bottom: 10 },
            yAxis: {
              type: 'category',
              data: (data.jobs || []).slice(0, 8).map(j => j.title).reverse(),
              axisLabel: { fontSize: 11, width: 80, overflow: 'truncate' },
              inverse: true,
            },
            xAxis: { type: 'value', name: '岗位数量' },
            series: [{
              data: (data.jobs || []).slice(0, 8).map((j, i) => ({
                value: j.job_count,
                itemStyle: {
                  color: {
                    type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                    colorStops: [
                      { offset: 0, color: '#f5222d' },
                      { offset: 1, color: '#ff7a45' },
                    ],
                  },
                  borderRadius: [0, 6, 6, 0],
                },
              })).reverse(),
              type: 'bar',
              barWidth: '55%',
              label: { show: true, position: 'right', fontSize: 10, formatter: '{c}' },
            }],
          }} style={{ height: 250 }} />
        )

      // ---- 发现7: 城市薪资溢价 ----
      case 'city_salary_premium':
        return (
          <ReactECharts option={{
            tooltip: {
              trigger: 'axis',
              formatter: (params) => {
                const p = params[0]
                const d = data.cities.find(c => c.city === p.name)
                if (!d) return p.name
                return (
                  `<strong>${d.city}</strong><br/>`
                  + `名义薪资: ${d.avg_salary}K<br/>`
                  + `购买力指数: ${d.purchasing_power}<br/>`
                  + `岗位数: ${d.job_count}`
                )
              },
            },
            grid: { left: 50, right: 50, top: 20, bottom: 20 },
            xAxis: {
              type: 'category',
              data: (data.cities || []).sort((a, b) => b.purchasing_power - a.purchasing_power).map(c => c.city),
              axisLabel: { rotate: 30, fontSize: 10 },
            },
            yAxis: { type: 'value', name: '购买力指数' },
            series: [{
              data: (data.cities || []).sort((a, b) => b.purchasing_power - a.purchasing_power).map((c, i) => ({
                value: c.purchasing_power,
                itemStyle: {
                  color: {
                    type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
                    colorStops: [
                      { offset: 0, color: c.purchasing_power > data.overall_avg_salary ? '#52c41a' : '#fa8c16' },
                      { offset: 1, color: c.purchasing_power > data.overall_avg_salary ? '#95de64' : '#ffc069' },
                    ],
                  },
                  borderRadius: [6, 6, 0, 0],
                },
              })),
              type: 'bar',
              barWidth: '55%',
              label: { show: true, position: 'top', fontSize: 10, formatter: '{c}' },
              markLine: {
                silent: true,
                data: [{
                  yAxis: data.overall_avg_salary,
                  label: { formatter: '均线' },
                }],
                lineStyle: { color: '#ff4d4f', type: 'dashed' },
              },
            }],
          }} style={{ height: 280 }} />
        )

      default:
        return null
    }
  }

  return (
    <div className="fade-in">
      {/* 页头 */}
      <div style={{ marginBottom: 24 }}>
        <Row align="middle" justify="space-between">
          <Col>
            <h3 className="page-title" style={{ margin: 0 }}>
              <ExperimentOutlined style={{ marginRight: 8, color: '#722ed1' }} />
              研究发现
            </h3>
          </Col>
          <Col>
            <Tag color="purple" style={{ fontSize: 13, padding: '2px 12px' }}>
              共 {insights.length} 项发现 · 基于 {totalJobs.toLocaleString()} 条数据
            </Tag>
          </Col>
        </Row>
      </div>

      {/* 摘要横幅 */}
      <Alert
        message="研究摘要"
        description={summary}
        type="info"
        showIcon
        icon={<BulbOutlined />}
        style={{ marginBottom: 24 }}
      />

      {/* 发现网格 */}
      <Row gutter={[20, 20]}>
        {insights.map((insight, idx) => {
          const levelConf = LEVEL_CONFIG[insight.level] || LEVEL_CONFIG.low

          return (
            <Col xs={24} lg={insight.data?.cities || insight.data?.skills || insight.data?.jobs ? 12 : 24} key={insight.id}>
              <Card
                className="insight-card"
                hoverable
                style={{
                  height: '100%',
                  borderLeft: `4px solid ${levelConf.color}`,
                }}
                title={
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span style={{ fontSize: 28 }}>{insight.icon}</span>
                    <div>
                      <div style={{ fontSize: 16, fontWeight: 700, color: '#1a1a1a' }}>
                        发现 {idx + 1}：{insight.title}
                      </div>
                      <div style={{ display: 'flex', gap: 8, marginTop: 4 }}>
                        <Tag color={TAG_COLORS[insight.tag] || 'default'}>{insight.tag}</Tag>
                        <Tag color={insight.level === 'high' ? 'red' : insight.level === 'medium' ? 'orange' : 'blue'}
                          style={{ fontSize: 10 }}>
                          {levelConf.icon} {levelConf.label}
                        </Tag>
                      </div>
                    </div>
                  </div>
                }
              >
                <Row gutter={[16, 16]}>
                  {/* 结论区 */}
                  <Col xs={24} lg={insight.data?.cities || insight.data?.skills || insight.data?.jobs ? 12 : 24}>
                    {/* 结论 */}
                    <div style={{
                      padding: '12px 16px', background: '#fafafa', borderRadius: 8,
                      borderLeft: '3px solid #1677ff', marginBottom: 16,
                    }}>
                      <div style={{ fontSize: 13, color: '#555', lineHeight: 1.9 }}
                        dangerouslySetInnerHTML={{ __html: insight.conclusion?.replace(/\*\*(.*?)\*\*/g, '<strong style="color:#1677ff">$1</strong>') }}
                      />
                    </div>

                    {/* 建议 */}
                    <div style={{
                      padding: '12px 16px', background: 'linear-gradient(135deg, #f6ffed, #e6f7ff)',
                      borderRadius: 8, border: '1px solid #b7eb8f',
                    }}>
                      <div style={{ fontSize: 12, color: '#999', marginBottom: 4 }}>
                        <BulbOutlined style={{ marginRight: 4, color: '#fa8c16' }} />
                        建议
                      </div>
                      <div style={{ fontSize: 13, color: '#555', lineHeight: 1.8 }}>
                        {insight.suggestion}
                      </div>
                    </div>
                  </Col>

                  {/* 图表区 */}
                  {insight.data?.cities || insight.data?.skills || insight.data?.jobs || insight.data?.distribution || insight.data?.industries || insight.data?.levels || insight.data?.growth_rates ? (
                    <Col xs={24} lg={12}>
                      <Card size="small" style={{ background: '#fafafa', border: '1px solid #f0f0f0' }}>
                        {renderChart(insight)}
                      </Card>
                    </Col>
                  ) : null}
                </Row>

                {/* 额外数据表（城市对比） */}
                {insight.data?.cities && insight.id === 'city_salary_premium' && (
                  <div style={{ marginTop: 12 }}>
                    <div style={{ fontSize: 12, color: '#999', marginBottom: 8 }}>
                      <DashboardOutlined style={{ marginRight: 4 }} />
                      城市薪资 vs 购买力详细对比
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                      {(insight.data.cities || []).sort((a, b) => b.purchasing_power - a.purchasing_power).slice(0, 8).map((c, i) => (
                        <Tag key={c.city}
                          color={c.premium_pct > 0 ? 'green' : 'default'}
                          style={{ fontSize: 11, padding: '2px 8px' }}>
                          {i + 1}. {c.city} ￥{c.avg_salary}K / 购买力 {c.purchasing_power}
                        </Tag>
                      ))}
                    </div>
                  </div>
                )}

                {/* 技能组合展示 */}
                {insight.id === 'skill_clusters' && insight.data?.clusters && (
                  <div style={{ marginTop: 12 }}>
                    <div style={{ fontSize: 12, color: '#999', marginBottom: 8 }}>
                      <PieChartOutlined style={{ marginRight: 4 }} />
                      推荐技能组合（按岗位方向）
                    </div>
                    <Row gutter={[8, 8]}>
                      {(insight.data.clusters || []).map(cluster => (
                        <Col xs={24} sm={12} key={cluster.name}>
                          <Card size="small" style={{ background: '#fafafa' }}>
                            <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 8, color: '#1677ff' }}>
                              {cluster.name}
                            </div>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                              {cluster.skills.map((s, i) => (
                                <Tag key={s} color={i === 0 ? 'blue' : 'default'} style={{ fontSize: 11 }}>
                                  {s}
                                </Tag>
                              ))}
                            </div>
                          </Card>
                        </Col>
                      ))}
                    </Row>
                  </div>
                )}
              </Card>
            </Col>
          )
        })}
      </Row>
    </div>
  )
}
