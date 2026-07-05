import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Statistic, Table, Spin, Tag, message } from 'antd'
import {
  FileTextOutlined,
  BankOutlined,
  EnvironmentOutlined,
  DollarOutlined,
  TrophyOutlined,
  FireOutlined,
} from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import { analysisAPI } from '../services/api'

const RANK_COLORS = ['#f5222d', '#fa541c', '#fa8c16', '#faad14', '#fadb14']
const HEAT_COLORS = ['#ff4d4f', '#ff7a45', '#ffa940', '#ffc53d', '#ffec3d',
  '#bae637', '#73d13d', '#36cfc9', '#1677ff', '#2f54eb',
  '#722ed1', '#9254de', '#b37feb', '#d3adf7', '#efdbff']

export default function DashboardPage() {
  const [loading, setLoading] = useState(true)
  const [data, setData] = useState(null)

  useEffect(() => {
    loadDashboard()
  }, [])

  const loadDashboard = async () => {
    try {
      setLoading(true)
      const result = await analysisAPI.getDashboard()
      setData(result)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 120 }}><Spin size="large" /></div>
  }

  if (!data) return null

  // ====================== 统计卡片 ======================

  // ====================== 1. 全国岗位热度排行 ======================
  const ranking = data.job_ranking || []

  const rankingColumns = [
    {
      title: '排名', dataIndex: 'rank', key: 'rank', width: 50,
      render: (r) => {
        if (r <= 3) return <Tag color={RANK_COLORS[r - 1]} style={{ fontWeight: 'bold', fontSize: 14 }}>{r}</Tag>
        return <span style={{ color: '#999' }}>{r}</span>
      },
    },
    { title: '岗位名称', dataIndex: 'title', key: 'title', render: (t) => <strong>{t}</strong> },
    { title: '岗位数量', dataIndex: 'count', key: 'count', align: 'right', render: (c) => c.toLocaleString() },
    {
      title: '平均薪资', dataIndex: 'avg_salary', key: 'avg_salary', align: 'right',
      render: (s) => <Tag color="green">{s}K</Tag>,
    },
  ]

  const jobBarOption = {
    title: { text: '岗位数量对比', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 100, right: 60, top: 50, bottom: 10 },
    yAxis: {
      type: 'category',
      data: ranking.slice(0, 15).map(r => r.title).reverse(),
      axisLabel: { fontSize: 11, width: 90, overflow: 'truncate' },
      inverse: true,
    },
    xAxis: { type: 'value', name: '岗位数' },
    series: [{
      data: ranking.slice(0, 15).map((r, i) => ({
        value: r.count,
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
      barWidth: '60%',
      label: { show: true, position: 'right', fontSize: 10 },
    }],
  }

  const jobDonutOption = {
    title: { text: '岗位占比分布', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'item', formatter: '{b}: {c}个 ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      center: ['50%', '55%'],
      data: ranking.slice(0, 10).map((r, i) => ({
        name: r.title,
        value: r.count,
        itemStyle: {
          color: HEAT_COLORS[i % HEAT_COLORS.length],
          borderRadius: 3,
          borderColor: '#fff',
          borderWidth: 2,
        },
      })),
      label: { formatter: '{b}\n{d}%', fontSize: 10 },
      roseType: 'area',
    }],
  }

  // ====================== 2. 城市就业热度 ======================
  const cities = data.city_employment || []

  const cityHeatOption = {
    title: { text: '城市就业热度 Top 20', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params) => {
        const p = params[0]
        const city = cities.find(c => c.city === p.name)
        if (!city) return p.name
        return `<strong>${p.name}</strong><br/>
          岗位数：${city.job_count.toLocaleString()}<br/>
          企业数：${city.company_count}<br/>
          均薪：${city.avg_salary}K`
      },
    },
    grid: { left: 70, right: 80, top: 50, bottom: 10 },
    yAxis: {
      type: 'category',
      data: cities.slice(0, 20).map(c => c.city).reverse(),
      axisLabel: { fontSize: 12 },
      inverse: true,
    },
    xAxis: { type: 'value', name: '岗位数量' },
    visualMap: {
      min: Math.min(...cities.slice(0, 20).map(c => c.job_count)),
      max: Math.max(...cities.slice(0, 20).map(c => c.job_count)),
      dimension: 0,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      text: ['多', '少'],
      inRange: {
        color: ['#e6f7ff', '#1677ff', '#002140'],
      },
      show: false,
    },
    series: [{
      data: cities.slice(0, 20).map((c, i) => ({
        value: c.job_count,
        itemStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: '#ff4d4f' },
              { offset: 0.5, color: '#ff7a45' },
              { offset: 1, color: '#ffa940' },
            ],
          },
          borderRadius: [0, 8, 8, 0],
        },
      })).reverse(),
      type: 'bar',
      barWidth: '65%',
      label: {
        show: true,
        position: 'right',
        fontSize: 11,
        formatter: '{c}',
      },
    }],
  }

  const cityTableColumns = [
    {
      title: '排名', dataIndex: 'rank', key: 'rank', width: 50,
      render: (r) => r <= 3
        ? <Tag color={RANK_COLORS[r - 1]} style={{ fontWeight: 'bold' }}>{r}</Tag>
        : <span style={{ color: '#999' }}>{r}</span>,
    },
    { title: '城市', dataIndex: 'city', key: 'city', render: (c) => <strong>{c}</strong> },
    { title: '岗位数', dataIndex: 'job_count', key: 'job_count', align: 'right', render: (c) => c.toLocaleString() },
    { title: '企业数', dataIndex: 'company_count', key: 'company_count', align: 'right' },
    {
      title: '均薪', dataIndex: 'avg_salary', key: 'avg_salary', align: 'right',
      render: (s) => <Tag color="green">{s}K</Tag>,
    },
  ]

  // ====================== 3. 学历需求分析 ======================
  const eduDist = data.education_distribution || []
  const expDist = data.experience_distribution || []

  const eduPieOption = {
    title: { text: '学历要求分布', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: { trigger: 'item', formatter: '{b}: {c}个 ({d}%)' },
    legend: { bottom: 10, type: 'scroll' },
    series: [{
      type: 'pie',
      radius: ['45%', '72%'],
      center: ['50%', '48%'],
      data: eduDist.map(e => ({
        name: e.name,
        value: e.count,
      })),
      label: {
        formatter: '{b}\n{d}%',
        fontSize: 12,
      },
      itemStyle: {
        borderRadius: 6,
        borderColor: '#fff',
        borderWidth: 3,
      },
      emphasis: {
        label: { fontSize: 18, fontWeight: 'bold' },
        scaleSize: 10,
      },
    }],
    color: ['#1677ff', '#52c41a', '#fa8c16', '#722ed1', '#ff4d4f'],
  }

  const expBarOption = {
    title: { text: '经验要求分布', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '8%', top: 50, bottom: 10 },
    xAxis: {
      type: 'category',
      data: expDist.map(e => e.name),
      axisLabel: { rotate: 20, fontSize: 11 },
    },
    yAxis: { type: 'value', name: '岗位数' },
    series: [{
      data: expDist.map((e, i) => ({
        value: e.count,
        itemStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#722ed1' },
              { offset: 1, color: '#d3adf7' },
            ],
          },
          borderRadius: [8, 8, 0, 0],
        },
      })),
      type: 'bar',
      barWidth: '45%',
      label: { show: true, position: 'top', fontSize: 12, fontWeight: 'bold' },
    }],
  }

  // ====================== 4. 薪资分析 ======================
  const salaryBreakdown = data.salary_breakdown || []

  // 构建箱线图数据
  const boxplotSeries = {}
  const boxplotCities = new Set()
  salaryBreakdown.forEach(item => {
    boxplotCities.add(item.city)
    if (!boxplotSeries[item.title]) boxplotSeries[item.title] = []
    boxplotSeries[item.title].push(item)
  })

  const cityList = Array.from(boxplotCities)
  const titleList = Object.keys(boxplotSeries).slice(0, 8)

  const boxPlotOption = {
    title: { text: '核心城市 × 热门岗位 薪资分布箱线图', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: {
      trigger: 'item',
      axisPointer: { type: 'shadow' },
    },
    grid: { left: '3%', right: '4%', top: 50, bottom: 60 },
    xAxis: {
      type: 'category',
      data: cityList,
      axisLabel: { rotate: 30, fontSize: 11 },
    },
    yAxis: { type: 'value', name: '薪资 (K/月)' },
    series: titleList.map((title, idx) => {
      const seriesData = cityList.map(city => {
        const item = (boxplotSeries[title] || []).find(s => s.city === city)
        if (item) {
          return [item.min, item.q1, item.median, item.q3, item.max]
        }
        return null
      })
      // Filter out nulls but keep positions for alignment
      const filtered = seriesData.map((d, i) => d ? {
        value: d,
        itemStyle: {
          borderColor: HEAT_COLORS[idx % HEAT_COLORS.length],
          color: HEAT_COLORS[idx % HEAT_COLORS.length] + '33',
        },
        _data: salaryBreakdown.find(s => s.city === cityList[i] && s.title === title),
      } : null).filter(Boolean)

      return {
        name: title,
        type: 'boxplot',
        data: filtered,
        itemStyle: {
          borderColor: HEAT_COLORS[idx % HEAT_COLORS.length],
          color: HEAT_COLORS[idx % HEAT_COLORS.length] + '33',
        },
      }
    }),
    legend: {
      bottom: 0,
      type: 'scroll',
      data: titleList,
    },
  }

  // 热门岗位各城市薪资对比柱状图
  const top3Jobs = ranking.slice(0, 3)
  const top6Cities = cities.slice(0, 6)

  const salaryCityCompareOption = {
    title: {
      text: `Top 3 热门岗位 × 6 城市薪资对比`,
      left: 'center',
      textStyle: { fontSize: 15, fontWeight: 'bold' },
    },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, type: 'scroll', data: top3Jobs.map(j => j.title) },
    grid: { left: '3%', right: '4%', top: 50, bottom: 60 },
    xAxis: {
      type: 'category',
      data: top6Cities.map(c => c.city),
      axisLabel: { rotate: 25, fontSize: 11 },
    },
    yAxis: { type: 'value', name: '平均薪资 (K/月)' },
    series: top3Jobs.map((job, idx) => {
      const jobTitle = job.title
      const citySalaries = top6Cities.map(city => {
        const match = salaryBreakdown.find(s => s.city === city.city && s.title === jobTitle)
        return match ? match.avg : null
      })
      return {
        name: jobTitle,
        type: 'bar',
        data: citySalaries,
        barGap: '10%',
        itemStyle: {
          color: HEAT_COLORS[idx * 4],
          borderRadius: [6, 6, 0, 0],
        },
        label: {
          show: true,
          position: 'top',
          fontSize: 10,
          formatter: (p) => p.value ? p.value + 'K' : '',
        },
      }
    }),
  }

  // 薪资区间分布
  const salaryRanges = data.salary_ranges || []
  const salaryRangeOption = {
    title: { text: '薪资区间分布', left: 'center', textStyle: { fontSize: 15, fontWeight: 'bold' } },
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '8%', top: 50, bottom: 10 },
    xAxis: {
      type: 'category',
      data: salaryRanges.map(r => r.range),
      axisLabel: { rotate: 30, fontSize: 11 },
    },
    yAxis: { type: 'value', name: '岗位数量' },
    series: [{
      data: salaryRanges.map(r => ({
        value: r.count,
        itemStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#52c41a' },
              { offset: 0.5, color: '#73d13d' },
              { offset: 1, color: '#b7eb8f' },
            ],
          },
          borderRadius: [8, 8, 0, 0],
        },
      })),
      type: 'bar',
      barWidth: '50%',
      label: { show: true, position: 'top', fontSize: 12, fontWeight: 'bold' },
    }],
  }

  // ====================== 渲染 ======================
  return (
    <div className="fade-in">
      <Row gutter={[8, 8]} align="middle" style={{ marginBottom: 20 }}>
        <Col>
          <h3 className="page-title" style={{ margin: 0 }}>数据概览</h3>
        </Col>
        <Col>
          <Tag icon={<FireOutlined />} color="red">实时</Tag>
        </Col>
      </Row>

      {/* ===== 统计卡片 ===== */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card className="stat-card" hoverable>
            <Statistic title="岗位总数" value={data.total_jobs}
              prefix={<FileTextOutlined />} valueStyle={{ color: '#1677ff' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card className="stat-card" hoverable>
            <Statistic title="企业数量" value={data.total_companies}
              prefix={<BankOutlined />} valueStyle={{ color: '#52c41a' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card className="stat-card" hoverable>
            <Statistic title="覆盖城市" value={data.total_cities}
              prefix={<EnvironmentOutlined />} valueStyle={{ color: '#fa8c16' }} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card className="stat-card" hoverable>
            <Statistic title="平均薪资(K/月)" value={data.avg_salary}
              prefix={<DollarOutlined />} suffix="K" precision={1}
              valueStyle={{ color: '#ff4d4f' }} />
          </Card>
        </Col>
      </Row>

      {/* ===== 1. 全国岗位热度排行 ===== */}
      <Card
        title={<span><TrophyOutlined style={{ color: '#f5222d', marginRight: 8 }} />全国岗位热度排行</span>}
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={8}>
            <Table
              columns={rankingColumns}
              dataSource={ranking}
              rowKey="rank"
              size="small"
              pagination={false}
              bordered
              locale={{ emptyText: '暂无数据' }}
            />
          </Col>
          <Col xs={24} lg={9}>
            <Card size="small"><ReactECharts option={jobBarOption} style={{ height: 380 }} /></Card>
          </Col>
          <Col xs={24} lg={7}>
            <Card size="small"><ReactECharts option={jobDonutOption} style={{ height: 380 }} /></Card>
          </Col>
        </Row>
      </Card>

      {/* ===== 2. 城市就业热度 ===== */}
      <Card
        title={<span><EnvironmentOutlined style={{ color: '#ff4d4f', marginRight: 8 }} />城市就业热度</span>}
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={8}>
            <Table
              columns={cityTableColumns}
              dataSource={cities.map((c, i) => ({ ...c, rank: i + 1 }))}
              rowKey="city"
              size="small"
              pagination={false}
              bordered
              locale={{ emptyText: '暂无数据' }}
            />
          </Col>
          <Col xs={24} lg={16}>
            <ReactECharts option={cityHeatOption} style={{ height: 500 }} />
          </Col>
        </Row>
      </Card>

      {/* ===== 3. 学历与经验需求分析 ===== */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={13}>
          <Card title={<span>📚 学历需求分析</span>}>
            <Row gutter={[16, 16]}>
              <Col xs={24} md={14}>
                <ReactECharts option={eduPieOption} style={{ height: 400 }} />
              </Col>
              <Col xs={24} md={10}>
                <Table
                  columns={[
                    { title: '学历', dataIndex: 'name', key: 'name' },
                    { title: '岗位数', dataIndex: 'count', key: 'count', align: 'right',
                      render: (c) => c.toLocaleString() },
                    {
                      title: '占比', dataIndex: 'percentage', key: 'percentage', align: 'right',
                      render: (p) => <Tag color={p > 30 ? 'blue' : p > 15 ? 'green' : 'orange'}>{p}%</Tag>,
                    },
                  ]}
                  dataSource={eduDist}
                  rowKey="name"
                  size="small"
                  pagination={false}
                  bordered
                  locale={{ emptyText: '暂无数据' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
        <Col xs={24} lg={11}>
          <Card title={<span>📊 经验需求分布</span>}>
            <ReactECharts option={expBarOption} style={{ height: 400 }} />
            <Table
              columns={[
                { title: '经验', dataIndex: 'name', key: 'name' },
                { title: '岗位数', dataIndex: 'count', key: 'count', align: 'right',
                  render: (c) => c.toLocaleString() },
              ]}
              dataSource={expDist}
              rowKey="name"
              size="small"
              pagination={false}
              bordered
              style={{ marginTop: 12 }}
              locale={{ emptyText: '暂无数据' }}
            />
          </Card>
        </Col>
      </Row>

      {/* ===== 4. 薪资分析 ===== */}
      <Card
        title={<span><DollarOutlined style={{ color: '#52c41a', marginRight: 8 }} />薪资分析</span>}
        style={{ marginBottom: 24 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={14}>
            <ReactECharts option={boxPlotOption} style={{ height: 450 }} />
          </Col>
          <Col xs={24} lg={10}>
            <ReactECharts option={salaryCityCompareOption} style={{ height: 450 }} />
          </Col>
          <Col xs={24}>
            <ReactECharts option={salaryRangeOption} style={{ height: 350 }} />
          </Col>
        </Row>
      </Card>
    </div>
  )
}
