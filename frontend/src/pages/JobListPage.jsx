import React, { useState, useEffect } from 'react'
import { Table, Card, Select, Input, Tag, Space, Button, Drawer, message, Row, Col } from 'antd'
import { SearchOutlined, ReloadOutlined, EyeOutlined, ClearOutlined } from '@ant-design/icons'
import { jobAPI } from '../services/api'

const { Option } = Select

export default function JobListPage() {
  const [loading, setLoading] = useState(false)
  const [jobs, setJobs] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState({})
  const [filterOptions, setFilterOptions] = useState({})
  const [filterValues, setFilterValues] = useState({
    keyword: '',
    city: undefined,
    industry: undefined,
    experience: undefined,
    education: undefined,
  })
  const [selectedJob, setSelectedJob] = useState(null)
  const [drawerOpen, setDrawerOpen] = useState(false)

  useEffect(() => {
    loadFilterOptions()
    loadJobs()
  }, [])

  const loadFilterOptions = async () => {
    try {
      const opts = await jobAPI.getFilterOptions()
      setFilterOptions(opts)
    } catch (err) {
      console.error('加载筛选选项失败', err)
    }
  }

  const loadJobs = async () => {
    try {
      setLoading(true)
      const data = await jobAPI.getList({ page, per_page: 20, ...filters })
      setJobs(data.jobs)
      setTotal(data.total)
    } catch (err) {
      message.error('加载失败: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFilter = (key, value) => {
    const newFilters = { ...filters, [key]: value || undefined }
    if (!value) delete newFilters[key]
    setFilters(newFilters)
    setFilterValues(prev => ({ ...prev, [key]: value || undefined }))
    setPage(1)
  }

  const handleClearFilters = () => {
    setFilters({})
    setFilterValues({
      keyword: '',
      city: undefined,
      industry: undefined,
      experience: undefined,
      education: undefined,
    })
    setPage(1)
  }

  const handleSearch = () => {
    setPage(1)
    loadJobs()
  }

  const handleView = async (job) => {
    try {
      const detail = await jobAPI.getDetail(job.id)
      setSelectedJob(detail)
      setDrawerOpen(true)
    } catch (err) {
      message.error('加载详情失败')
    }
  }

  useEffect(() => {
    loadJobs()
  }, [page, filters])

  const columns = [
    {
      title: '岗位名称',
      dataIndex: 'title',
      key: 'title',
      width: 180,
      render: (text) => <strong style={{ color: '#1677ff' }}>{text}</strong>,
    },
    {
      title: '公司',
      dataIndex: 'company',
      key: 'company',
      width: 180,
    },
    {
      title: '城市',
      dataIndex: 'city',
      key: 'city',
      width: 80,
    },
    {
      title: '薪资(K/月)',
      key: 'salary',
      width: 140,
      render: (_, record) => (
        <Tag color="green">{record.salary_min}-{record.salary_max}K</Tag>
      ),
      sorter: (a, b) => a.salary_avg - b.salary_avg,
    },
    {
      title: '经验',
      dataIndex: 'experience',
      key: 'experience',
      width: 100,
    },
    {
      title: '学历',
      dataIndex: 'education',
      key: 'education',
      width: 80,
    },
    {
      title: '行业',
      dataIndex: 'industry',
      key: 'industry',
      width: 100,
    },
    {
      title: '技能',
      key: 'skills',
      render: (_, record) => (
        <Space size={[0, 4]} wrap>
          {(record.skills || []).slice(0, 4).map(s => (
            <Tag key={s} color="blue" style={{ fontSize: 11 }}>{s}</Tag>
          ))}
          {(record.skills || []).length > 4 && <Tag>+{record.skills.length - 4}</Tag>}
        </Space>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 80,
      render: (_, record) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => handleView(record)}>
          详情
        </Button>
      ),
    },
  ]

  return (
    <div className="fade-in">
      <h3 className="page-title">岗位列表</h3>

      {/* 筛选栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[12, 12]} align="middle">
          <Col xs={24} sm={6}>
            <Input
              placeholder="搜索岗位/公司"
              prefix={<SearchOutlined />}
              allowClear
              value={filterValues.keyword}
              onChange={e => handleFilter('keyword', e.target.value)}
              onPressEnter={handleSearch}
            />
          </Col>
          <Col xs={12} sm={3}>
            <Select
              placeholder="城市"
              allowClear
              style={{ width: '100%' }}
              value={filterValues.city}
              onChange={v => handleFilter('city', v)}
            >
              {(filterOptions.cities || []).map(c => (
                <Option key={c} value={c}>{c}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={12} sm={3}>
            <Select
              placeholder="行业"
              allowClear
              style={{ width: '100%' }}
              value={filterValues.industry}
              onChange={v => handleFilter('industry', v)}
            >
              {(filterOptions.industries || []).map(i => (
                <Option key={i} value={i}>{i}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={12} sm={3}>
            <Select
              placeholder="经验要求"
              allowClear
              style={{ width: '100%' }}
              value={filterValues.experience}
              onChange={v => handleFilter('experience', v)}
            >
              {(filterOptions.experiences || []).map(e => (
                <Option key={e} value={e}>{e}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={12} sm={3}>
            <Select
              placeholder="学历要求"
              allowClear
              style={{ width: '100%' }}
              value={filterValues.education}
              onChange={v => handleFilter('education', v)}
            >
              {(filterOptions.educations || []).map(e => (
                <Option key={e} value={e}>{e}</Option>
              ))}
            </Select>
          </Col>
          <Col xs={12} sm={3}>
            <Button type="primary" icon={<ReloadOutlined />} onClick={handleSearch} block>
              查询
            </Button>
          </Col>
          <Col xs={12} sm={3}>
            <Button icon={<ClearOutlined />} onClick={handleClearFilters} block>
              清除筛选
            </Button>
          </Col>
        </Row>
      </Card>

      {/* 岗位表格 */}
      <Card>
        <Table
          columns={columns}
          dataSource={jobs}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            total: total,
            pageSize: 20,
            onChange: setPage,
            showSizeChanger: false,
            showTotal: (t) => `共 ${t} 条`,
          }}
          scroll={{ x: 1200 }}
          size="middle"
        />
      </Card>

      {/* 详情抽屉 */}
      <Drawer
        title="岗位详情"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={600}
      >
        {selectedJob && (
          <div>
            <h2 style={{ color: '#1677ff', marginBottom: 8 }}>{selectedJob.title}</h2>
            <p style={{ fontSize: 16, color: '#666', marginBottom: 16 }}>{selectedJob.company}</p>

            <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
              <Col span={8}><Tag color="green">{selectedJob.salary_min}-{selectedJob.salary_max}K/月</Tag></Col>
              <Col span={8}><Tag color="blue">{selectedJob.city} {selectedJob.district}</Tag></Col>
              <Col span={8}><Tag>{selectedJob.experience}</Tag></Col>
              <Col span={8}><Tag>{selectedJob.education}</Tag></Col>
              <Col span={8}><Tag>{selectedJob.industry}</Tag></Col>
              <Col span={8}><Tag>{selectedJob.job_type}</Tag></Col>
            </Row>

            <div style={{ marginBottom: 16 }}>
              <strong>所需技能：</strong>
              <div style={{ marginTop: 8 }}>
                {(selectedJob.skills || []).map(s => (
                  <Tag key={s} color="blue" style={{ marginBottom: 4 }}>{s}</Tag>
                ))}
              </div>
            </div>

            <div style={{ marginBottom: 16 }}>
              <h4>岗位描述</h4>
              <p style={{ whiteSpace: 'pre-wrap', color: '#555', lineHeight: 1.8 }}>
                {selectedJob.description}
              </p>
            </div>

            <div>
              <h4>任职要求</h4>
              <p style={{ whiteSpace: 'pre-wrap', color: '#555', lineHeight: 1.8 }}>
                {selectedJob.requirements}
              </p>
            </div>

            <div style={{ marginTop: 24, color: '#999', fontSize: 12 }}>
              <p>数据来源: {selectedJob.source}</p>
              <p>发布日期: {selectedJob.publish_date}</p>
            </div>
          </div>
        )}
      </Drawer>
    </div>
  )
}
