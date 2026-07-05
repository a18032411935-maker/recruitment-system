import React, { useState, useEffect } from 'react'
import { Row, Col, Card, Spin, Slider, message } from 'antd'
import { FireOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import { analysisAPI } from '../services/api'

export default function SkillAnalysisPage() {
  const [loading, setLoading] = useState(true)
  const [skillData, setSkillData] = useState(null)

  useEffect(() => {
    loadSkillData(50)
  }, [])

  const loadSkillData = async (top) => {
    try {
      setLoading(true)
      const data = await analysisAPI.getSkillKeywords(top)
      setSkillData(data)
    } catch (err) {
      message.error('数据加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', paddingTop: 100 }}><Spin size="large" /></div>
  }

  const skillBarOption = {
    title: { text: '热门技能需求 Top 50', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: (skillData?.top_skills || []).map(s => s.name),
      axisLabel: { rotate: 60, fontSize: 10, interval: 0 }
    },
    yAxis: { type: 'value', name: '需求频次' },
    series: [{
      data: (skillData?.top_skills || []).map(s => s.frequency),
      type: 'bar',
      itemStyle: {
        color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: '#fa8c16' }, { offset: 1, color: '#ffd591' }],
        },
        borderRadius: [4, 4, 0, 0],
      },
      barWidth: '70%',
    }],
    grid: { left: '3%', right: '4%', bottom: '25%', top: '10%', containLabel: true }
  }

  const skillCategoryOption = {
    title: { text: '技能分类分布', left: 'center' },
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      center: ['50%', '55%'],
      data: (skillData?.categories || []).map(c => ({
        name: c.category || '未分类',
        value: c.skill_count,
      })),
      label: { formatter: '{b}\n{d}%', fontSize: 11 },
      itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 2 },
      roseType: 'area',
    }],
  }

  const skillTreemapOption = {
    title: { text: '技能需求热力图谱', left: 'center' },
    tooltip: { trigger: 'item', formatter: '{b}: {c}次' },
    series: [{
      type: 'treemap',
      roam: false,
      nodeClick: false,
      breadcrumb: { show: false },
      label: { show: true, formatter: '{b}', fontSize: 11 },
      data: (skillData?.top_skills || []).slice(0, 30).map((s, i) => ({
        name: s.name,
        value: s.frequency,
        itemStyle: {
          color: `hsl(${30 - i * 0.8}, 70%, ${50 + i * 0.8}%)`
        }
      })),
    }],
  }

  return (
    <div className="fade-in">
      <h3 className="page-title">技能热度分析</h3>

      {/* 技能分类概览卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 14, color: '#666', marginBottom: 8 }}>
                <FireOutlined style={{ color: '#fa8c16', marginRight: 4 }} />
                技能种类
              </div>
              <div style={{ fontSize: 36, fontWeight: 'bold', color: '#1677ff' }}>
                {skillData?.top_skills?.length || 0}
              </div>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 14, color: '#666', marginBottom: 8 }}>
                <FireOutlined style={{ color: '#ff4d4f', marginRight: 4 }} />
                最热门技能
              </div>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: '#ff4d4f' }}>
                {skillData?.top_skills?.[0]?.name || '—'}
              </div>
            </div>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 14, color: '#666', marginBottom: 8 }}>
                <FireOutlined style={{ color: '#52c41a', marginRight: 4 }} />
                总需求频次
              </div>
              <div style={{ fontSize: 36, fontWeight: 'bold', color: '#52c41a' }}>
                {(skillData?.top_skills || []).reduce((sum, s) => sum + s.frequency, 0).toLocaleString()}
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 图表区 */}
      <Row gutter={[16, 16]}>
        <Col xs={24}>
          <Card>
            <ReactECharts option={skillBarOption} style={{ height: 500 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card>
            <ReactECharts option={skillCategoryOption} style={{ height: 400 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card>
            <ReactECharts option={skillTreemapOption} style={{ height: 400 }} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
