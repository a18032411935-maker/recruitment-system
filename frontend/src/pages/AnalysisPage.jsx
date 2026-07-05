import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Spin, Tabs, message } from 'antd'
import ReactECharts from 'echarts-for-react'
import { analysisAPI } from '../services/api'

export default function AnalysisPage() {
  const [loading, setLoading] = useState(true)
  const [reqData, setReqData] = useState(null)
  const [industryData, setIndustryData] = useState(null)
  const [salaryData, setSalaryData] = useState(null)
  const [regionalData, setRegionalData] = useState(null)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [req, ind, sal, reg] = await Promise.all([
        analysisAPI.getRequirementAnalysis(),
        analysisAPI.getIndustryDemand(),
        analysisAPI.getSalaryDistribution(),
        analysisAPI.getRegionalHeat(),
      ])
      setReqData(req)
      setIndustryData(ind)
      setSalaryData(sal)
      setRegionalData(reg)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 100 }}><Spin size="large" /></div>
  }

  // 学历分布饼图
  const eduPieOption = {
    title: { text: '学历要求分布', left: 'center' },
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: (reqData?.education_distribution || []).map(e => ({ name: e.name, value: e.count })),
      label: { formatter: '{b}\n{d}%' },
      itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 2 },
    }],
  }

  // 经验分布饼图
  const expPieOption = {
    title: { text: '经验要求分布', left: 'center' },
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: (reqData?.experience_distribution || []).map(e => ({ name: e.name, value: e.count })),
      label: { formatter: '{b}\n{d}%' },
      itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 2 },
    }],
  }

  // 学历-薪资关系
  const eduSalaryOption = {
    title: { text: '学历与薪资关系', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: (reqData?.education_salary || []).map(e => e.name) },
    yAxis: { type: 'value', name: '平均薪资(K)' },
    series: [{
      data: (reqData?.education_salary || []).map(e => e.avg_salary),
      type: 'bar',
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: '#722ed1' },
            { offset: 1, color: '#b37feb' },
          ],
        },
        borderRadius: [6, 6, 0, 0],
      },
      barWidth: '40%',
    }],
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true }
  }

  // 经验-薪资关系
  const expSalaryOption = {
    title: { text: '经验与薪资关系', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: (reqData?.experience_salary || []).map(e => e.name) },
    yAxis: { type: 'value', name: '平均薪资(K)' },
    series: [{
      data: (reqData?.experience_salary || []).map(e => e.avg_salary),
      type: 'line',
      smooth: true,
      lineStyle: { width: 3, color: '#1677ff' },
      itemStyle: { color: '#1677ff' },
      areaStyle: {
        color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22,119,255,0.3)' },
            { offset: 1, color: 'rgba(22,119,255,0.05)' },
          ],
        },
      },
    }],
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true }
  }

  // 行业需求横向柱状图
  const industryOption = {
    title: { text: '行业岗位需求', left: 'center' },
    tooltip: { trigger: 'axis' },
    yAxis: {
      type: 'category',
      data: (industryData?.industries || []).map(i => i.name).reverse(),
      axisLabel: { fontSize: 12 },
    },
    xAxis: { type: 'value', name: '岗位数量' },
    series: [{
      data: (industryData?.industries || []).map(i => i.count).reverse(),
      type: 'bar',
      itemStyle: { color: '#13c2c2', borderRadius: [0, 6, 6, 0] },
      barWidth: '50%',
    }],
    grid: { left: '15%', right: '4%', bottom: '3%', containLabel: true }
  }

  // 热门岗位
  const hotJobOption = {
    title: { text: '热门岗位 Top 15', left: 'center' },
    tooltip: { trigger: 'axis' },
    yAxis: {
      type: 'category',
      data: (industryData?.hot_jobs || []).slice(0, 15).map(j => j.title).reverse(),
    },
    xAxis: { type: 'value', name: '岗位数量' },
    series: [{
      data: (industryData?.hot_jobs || []).slice(0, 15).map(j => j.count).reverse(),
      type: 'bar',
      itemStyle: { color: '#fa8c16', borderRadius: [0, 6, 6, 0] },
      barWidth: '50%',
    }],
    grid: { left: '20%', right: '4%', bottom: '3%', containLabel: true }
  }

  // 城市岗位热力图数据
  const regionalMapOption = {
    title: { text: '地区就业热度 Top 15', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: (regionalData || []).slice(0, 15).map(r => r.city),
      axisLabel: { rotate: 30 }
    },
    yAxis: { type: 'value', name: '岗位数量' },
    series: [{
      data: (regionalData || []).slice(0, 15).map(r => r.job_count),
      type: 'bar',
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: '#ff4d4f' },
            { offset: 0.5, color: '#ff7a45' },
            { offset: 1, color: '#ffa940' },
          ],
        },
        borderRadius: [6, 6, 0, 0],
      },
      barWidth: '60%',
    }],
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true }
  }

  // 行业薪资对比
  const industrySalaryOption = {
    title: { text: '各行业平均薪资', left: 'center' },
    tooltip: { trigger: 'axis' },
    yAxis: {
      type: 'category',
      data: (salaryData?.industry_salary || []).map(i => i.industry).reverse(),
    },
    xAxis: { type: 'value', name: '平均薪资(K)' },
    series: [{
      data: (salaryData?.industry_salary || []).map(i => i.avg_salary).reverse(),
      type: 'bar',
      itemStyle: { color: '#722ed1', borderRadius: [0, 6, 6, 0] },
      barWidth: '50%',
    }],
    grid: { left: '15%', right: '4%', bottom: '3%', containLabel: true }
  }

  const tabItems = [
    {
      key: 'requirement',
      label: '岗位需求分析',
      children: (
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={eduPieOption} style={{ height: 350 }} /></Card>
          </Col>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={expPieOption} style={{ height: 350 }} /></Card>
          </Col>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={eduSalaryOption} style={{ height: 350 }} /></Card>
          </Col>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={expSalaryOption} style={{ height: 350 }} /></Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'salary',
      label: '薪资水平分析',
      children: (
        <Row gutter={[16, 16]}>
          <Col xs={24}>
            <Card><ReactECharts option={industrySalaryOption} style={{ height: 400 }} /></Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'regional',
      label: '地区热度分析',
      children: (
        <Row gutter={[16, 16]}>
          <Col xs={24}>
            <Card><ReactECharts option={regionalMapOption} style={{ height: 400 }} /></Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'industry',
      label: '行业趋势',
      children: (
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={industryOption} style={{ height: 400 }} /></Card>
          </Col>
          <Col xs={24} md={12}>
            <Card><ReactECharts option={hotJobOption} style={{ height: 400 }} /></Card>
          </Col>
        </Row>
      ),
    },
  ]

  return (
    <div className="fade-in">
      <h3 className="page-title">数据分析</h3>
      <Card>
        <Tabs defaultActiveKey="requirement" items={tabItems} />
      </Card>
    </div>
  )
}
