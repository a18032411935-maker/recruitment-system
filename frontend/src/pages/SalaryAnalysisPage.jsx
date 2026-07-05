import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Select, Spin, message } from 'antd'
import { FilterOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import { analysisAPI, jobAPI } from '../services/api'

const { Option } = Select

export default function SalaryAnalysisPage() {
  const [loading, setLoading] = useState(true)
  const [salaryData, setSalaryData] = useState(null)
  const [filterOptions, setFilterOptions] = useState({})
  const [filters, setFilters] = useState({ city: '', industry: '', experience: '' })

  useEffect(() => {
    loadFilterOptions()
    loadSalaryData()
  }, [])

  useEffect(() => {
    loadSalaryData()
  }, [filters])

  const loadFilterOptions = async () => {
    try {
      const opts = await jobAPI.getFilterOptions()
      setFilterOptions(opts)
    } catch (err) {
      console.error('加载筛选选项失败', err)
    }
  }

  const loadSalaryData = async () => {
    try {
      setLoading(true)
      const params = {}
      if (filters.city) params.city = filters.city
      if (filters.industry) params.industry = filters.industry
      if (filters.experience) params.experience = filters.experience
      const data = await analysisAPI.getSalaryDistribution(params)
      setSalaryData(data)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFilter = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value || '' }))
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 100 }}><Spin size="large" /></div>
  }

  const salaryRangeOption = {
    title: { text: '薪资区间分布', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: (salaryData?.salary_ranges || []).map(r => r.range),
      axisLabel: { rotate: 30 }
    },
    yAxis: { type: 'value', name: '岗位数量' },
    series: [{
      data: (salaryData?.salary_ranges || []).map(r => r.count),
      type: 'bar',
      itemStyle: {
        color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: '#1677ff' }, { offset: 1, color: '#69b1ff' }],
        },
        borderRadius: [6, 6, 0, 0],
      },
      barWidth: '50%',
      label: { show: true, position: 'top', fontSize: 11 },
    }],
    grid: { left: '3%', right: '4%', bottom: '15%', top: '15%', containLabel: true }
  }

  const citySalaryOption = {
    title: { text: '各城市平均薪资 Top 15 (K/月)', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: (salaryData?.city_salary || []).slice(0, 15).map(c => c.city),
      axisLabel: { rotate: 45 }
    },
    yAxis: { type: 'value', name: '平均薪资(K)' },
    series: [{
      data: (salaryData?.city_salary || []).slice(0, 15).map(c => c.avg_salary),
      type: 'bar',
      itemStyle: { color: '#52c41a', borderRadius: [6, 6, 0, 0] },
      barWidth: '60%',
      label: { show: true, position: 'top', fontSize: 10, formatter: '{c}K' },
    }],
    grid: { left: '3%', right: '4%', bottom: '20%', top: '15%', containLabel: true }
  }

  const industrySalaryOption = {
    title: { text: '各行业平均薪资', left: 'center' },
    tooltip: { trigger: 'axis' },
    yAxis: {
      type: 'category',
      data: (salaryData?.industry_salary || []).map(i => i.industry).reverse(),
      axisLabel: { fontSize: 12 },
    },
    xAxis: { type: 'value', name: '平均薪资(K)' },
    series: [{
      data: (salaryData?.industry_salary || []).map(i => i.avg_salary).reverse(),
      type: 'bar',
      itemStyle: { color: '#722ed1', borderRadius: [0, 6, 6, 0] },
      barWidth: '50%',
      label: { show: true, position: 'right', fontSize: 11, formatter: '{c}K' },
    }],
    grid: { left: '15%', right: '8%', bottom: '3%', containLabel: true }
  }

  return (
    <div className="fade-in">
      <h3 className="page-title">薪资分析</h3>

      {/* 筛选栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[12, 12]} align="middle">
          <Col>
            <FilterOutlined style={{ marginRight: 8, color: '#1677ff' }} />
            <span style={{ color: '#666', marginRight: 16 }}>筛选条件：</span>
          </Col>
          <Col xs={24} sm={6}>
            <Select
              placeholder="选择城市"
              allowClear
              style={{ width: '100%' }}
              value={filters.city || undefined}
              onChange={v => handleFilter('city', v)}
            >
              {(filterOptions.cities || []).map(c => (
                <Option key={c} value={c}>{c}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={6}>
            <Select
              placeholder="选择行业"
              allowClear
              style={{ width: '100%' }}
              value={filters.industry || undefined}
              onChange={v => handleFilter('industry', v)}
            >
              {(filterOptions.industries || []).map(i => (
                <Option key={i} value={i}>{i}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={6}>
            <Select
              placeholder="经验要求"
              allowClear
              style={{ width: '100%' }}
              value={filters.experience || undefined}
              onChange={v => handleFilter('experience', v)}
            >
              {(filterOptions.experiences || []).map(e => (
                <Option key={e} value={e}>{e}</Option>
              ))}
            </Select>
          </Col>
        </Row>
      </Card>

      {/* 图表区 */}
      <Row gutter={[16, 16]}>
        <Col xs={24}>
          <Card>
            <ReactECharts option={salaryRangeOption} style={{ height: 400 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card>
            <ReactECharts option={citySalaryOption} style={{ height: 450 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card>
            <ReactECharts option={industrySalaryOption} style={{ height: 450 }} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
