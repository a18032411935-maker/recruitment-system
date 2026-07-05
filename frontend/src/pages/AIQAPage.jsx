import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Row, Col, Card, Input, Button, List, Tag, Spin, Typography, message, Progress, Tooltip, Statistic } from 'antd'
import {
  SendOutlined, RobotOutlined, UserOutlined, BulbOutlined, DeleteOutlined,
  SearchOutlined, DatabaseOutlined, ThunderboltOutlined, AimOutlined,
  DollarOutlined, EnvironmentOutlined,
} from '@ant-design/icons'
import { aiAPI } from '../services/api'

const { TextArea } = Input
const { Title, Paragraph, Text } = Typography

export default function AIQAPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: '你好！我是你的AI职业规划助手 👋\n\n我接入了**招聘数据库 RAG 检索增强系统**，每次回答前会先查询数据库中的真实岗位数据，再为你生成答案。\n\n我可以帮你：\n• 📊 查询具体城市/岗位的薪资数据\n• 💰 分析行业薪资水平和趋势\n• 📚 制定技能提升路线\n• 🎯 提供职业转型建议\n• 📝 优化简历和面试准备\n\n请问有什么我可以帮到你的？',
      process_detail: null,
    }
  ])
  const [inputValue, setInputValue] = useState('')
  const [loading, setLoading] = useState(false)
  const [loadingStage, setLoadingStage] = useState('')  // 加载阶段提示
  const [suggestions, setSuggestions] = useState([])
  const messagesEndRef = useRef(null)
  const textAreaRef = useRef(null)

  useEffect(() => {
    loadSuggestions()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    if (!loading && messages.length > 1) {
      const timer = setTimeout(() => {
        textAreaRef.current?.focus()
      }, 100)
      return () => clearTimeout(timer)
    }
  }, [loading, messages.length])

  const loadSuggestions = async () => {
    try {
      const data = await aiAPI.getSuggestions()
      setSuggestions(data || [])
    } catch (err) {
      console.error('加载建议失败', err)
    }
  }

  const handleSend = useCallback(async () => {
    const text = inputValue.trim()
    if (!text || loading) return

    const userMsg = { role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])
    setInputValue('')
    setLoading(true)
    setLoadingStage('🔍 正在检索招聘数据库...')

    // 模拟进度阶段
    const stageTimer1 = setTimeout(() => setLoadingStage('📊 命中记录，正在提取统计数据...'), 600)
    const stageTimer2 = setTimeout(() => setLoadingStage('🤖 AI 正在分析数据并生成回答...'), 1400)

    try {
      const history = messages.map(m => ({ role: m.role, content: m.content }))
      const data = await aiAPI.chat(text, history)

      clearTimeout(stageTimer1)
      clearTimeout(stageTimer2)

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        source: data.source,
        process_detail: data.process_detail || null,
      }])
    } catch (err) {
      clearTimeout(stageTimer1)
      clearTimeout(stageTimer2)
      message.error('对话失败: ' + (err.message || '未知错误'))
    } finally {
      setLoading(false)
      setLoadingStage('')
    }
  }, [inputValue, loading, messages])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleSuggestion = (text) => {
    setInputValue(text)
  }

  const handleClear = () => {
    setMessages([messages[0]])
    message.success('对话已清空')
  }

  // 渲染检索元数据条
  const renderProcessDetail = (pd) => {
    if (!pd || !pd.total_hits) return null

    const hitRateColor = pd.hit_rate >= 80 ? '#52c41a' : pd.hit_rate >= 40 ? '#fa8c16' : '#ff4d4f'

    return (
      <div style={{
        marginTop: 12,
        padding: '10px 14px',
        background: 'linear-gradient(135deg, #f0f5ff 0%, #e6f7ff 100%)',
        borderRadius: 8,
        border: '1px solid #91d5ff',
      }}>
        <div style={{
          display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8,
          fontSize: 12, color: '#1677ff', fontWeight: 600,
        }}>
          <DatabaseOutlined />
          <span>RAG 检索增强</span>
          <Tag color="blue" style={{ fontSize: 10, marginLeft: 4 }}>{pd.method || 'RAG'}</Tag>
        </div>

        <Row gutter={[8, 8]}>
          <Col xs={12} sm={6}>
            <div style={{ fontSize: 11, color: '#999', marginBottom: 2 }}>
              <SearchOutlined style={{ marginRight: 4 }} />检索命中
            </div>
            <Text strong style={{ fontSize: 14, color: '#1677ff' }}>
              {pd.total_hits.toLocaleString()}
              <Text style={{ fontSize: 10, color: '#999' }}> 条</Text>
            </Text>
          </Col>
          <Col xs={12} sm={6}>
            <div style={{ fontSize: 11, color: '#999', marginBottom: 2 }}>
              <AimOutlined style={{ marginRight: 4 }} />命中率
            </div>
            <Text strong style={{ fontSize: 14, color: hitRateColor }}>
              {pd.hit_rate}%
            </Text>
          </Col>
          {pd.stats?.avg_salary > 0 && (
            <Col xs={12} sm={6}>
              <div style={{ fontSize: 11, color: '#999', marginBottom: 2 }}>
                <DollarOutlined style={{ marginRight: 4 }} />检索均薪
              </div>
              <Text strong style={{ fontSize: 14, color: '#52c41a' }}>
                {pd.stats.avg_salary}
                <Text style={{ fontSize: 10, color: '#999' }}> K</Text>
              </Text>
            </Col>
          )}
          <Col xs={12} sm={6}>
            <div style={{ fontSize: 11, color: '#999', marginBottom: 2 }}>
              <ThunderboltOutlined style={{ marginRight: 4 }} />检索耗时
            </div>
            <Text strong style={{ fontSize: 14, color: '#722ed1' }}>
              {pd.search_time_ms}
              <Text style={{ fontSize: 10, color: '#999' }}> ms</Text>
            </Text>
          </Col>
        </Row>

        {/* 过滤条件 */}
        {pd.filters_applied && pd.filters_applied.length > 0 && (
          <div style={{ marginTop: 8 }}>
            {pd.filters_applied.map((f, i) => {
              const labelMap = { city: '城市', job_title: '岗位', keyword: '关键词' }
              return (
                <Tag key={i} color="geekblue" style={{ fontSize: 10, marginBottom: 2 }}>
                  {labelMap[f.type] || f.type}: {f.values.join(', ')}
                </Tag>
              )
            })}
          </div>
        )}

        {/* 城市分布 */}
        {pd.stats?.city_distribution && pd.stats.city_distribution.length > 0 && (
          <div style={{ marginTop: 6, display: 'flex', flexWrap: 'wrap', gap: 4, alignItems: 'center' }}>
            <EnvironmentOutlined style={{ fontSize: 11, color: '#999' }} />
            {pd.stats.city_distribution.map((c, i) => (
              <Tag key={i} color="cyan" style={{ fontSize: 10, marginRight: 0 }}>
                {c.city} ({c.count})
              </Tag>
            ))}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="fade-in" style={{ height: 'calc(100vh - 140px)', display: 'flex', flexDirection: 'column' }}>
      <h3 className="page-title" style={{ flexShrink: 0 }}>
        AI 职业规划顾问
        <Tag color="purple" style={{ marginLeft: 12, verticalAlign: 'middle' }}>
          <DatabaseOutlined /> RAG 检索增强
        </Tag>
      </h3>

      <Row gutter={24} style={{ flex: 1, minHeight: 0 }}>
        {/* ============ 聊天区域 ============ */}
        <Col xs={24} md={17} style={{ height: '100%' }}>
          <Card
            title={
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <RobotOutlined style={{ color: '#1677ff', fontSize: 20 }} />
                <span>AI 职业规划顾问</span>
                <Tag color="green">DeepSeek V4</Tag>
                <Tag color="purple" style={{ fontSize: 11 }}>
                  <DatabaseOutlined /> RAG
                </Tag>
              </div>
            }
            extra={
              <Button icon={<DeleteOutlined />} onClick={handleClear} type="text" size="small">
                清空对话
              </Button>
            }
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
            styles={{ body: { flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', padding: '16px 24px' } }}
          >
            {/* 消息列表 */}
            <div style={{
              flex: 1, overflow: 'auto', padding: '16px 0',
              display: 'flex', flexDirection: 'column', gap: 16,
            }}>
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                    alignItems: 'flex-start',
                    gap: 8,
                  }}
                >
                  {msg.role === 'assistant' && (
                    <div style={{
                      width: 36, height: 36, borderRadius: '50%', flexShrink: 0,
                      background: 'linear-gradient(135deg, #1677ff, #69b1ff)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}>
                      <RobotOutlined style={{ color: '#fff' }} />
                    </div>
                  )}
                  <div style={{
                    maxWidth: '78%',
                    padding: '10px 16px',
                    borderRadius: msg.role === 'user' ? '16px 4px 16px 16px' : '4px 16px 16px 16px',
                    background: msg.role === 'user'
                      ? 'linear-gradient(135deg, #1677ff, #4096ff)'
                      : '#f5f5f5',
                    color: msg.role === 'user' ? '#fff' : '#333',
                    whiteSpace: 'pre-wrap',
                    fontSize: 14,
                    lineHeight: 1.7,
                  }}>
                    {msg.content}

                    {/* 检索元数据（仅 assistant 消息且有 process_detail 时显示）*/}
                    {msg.role === 'assistant' && msg.process_detail &&
                      renderProcessDetail(msg.process_detail)}

                    {msg.role === 'assistant' && msg.source && msg.source !== 'local' && (
                      <div style={{ fontSize: 10, marginTop: 6, opacity: 0.5 }}>
                        powered by {msg.source}
                      </div>
                    )}
                  </div>
                  {msg.role === 'user' && (
                    <div style={{
                      width: 36, height: 36, borderRadius: '50%', flexShrink: 0,
                      background: '#e6f4ff',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}>
                      <UserOutlined style={{ color: '#1677ff' }} />
                    </div>
                  )}
                </div>
              ))}

              {/* 加载状态 — 显示 RAG 阶段 */}
              {loading && (
                <div style={{
                  display: 'flex', alignItems: 'center', gap: 12,
                  padding: '12px 16px', marginLeft: 44,
                  background: '#fafafa', borderRadius: 12, border: '1px solid #f0f0f0',
                }}>
                  <Spin size="small" />
                  <div>
                    <div style={{ fontSize: 13, color: '#333', fontWeight: 500 }}>
                      {loadingStage || '处理中...'}
                    </div>
                    <div style={{ fontSize: 11, color: '#999', marginTop: 2 }}>
                      RAG 检索增强 · 数据驱动回答
                    </div>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* 输入区域 */}
            <div style={{ borderTop: '1px solid #f0f0f0', paddingTop: 12, display: 'flex', gap: 8 }}>
              <TextArea
                ref={textAreaRef}
                value={inputValue}
                onChange={e => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="输入你的职业问题，如：上海AI工程师平均薪资是多少？"
                autoSize={{ minRows: 2, maxRows: 4 }}
                disabled={loading}
                style={{ flex: 1 }}
              />
              <Button
                type="primary"
                icon={<SendOutlined />}
                onClick={handleSend}
                loading={loading}
                disabled={!inputValue.trim()}
                style={{ height: 'auto' }}
              >
                发送
              </Button>
            </div>
          </Card>
        </Col>

        {/* ============ 右侧面板 ============ */}
        <Col xs={24} md={7}>
          {/* 推荐问题 */}
          <Card
            title={<span><BulbOutlined style={{ color: '#fa8c16' }} /> 推荐问题</span>}
            style={{ marginBottom: 16 }}
          >
            <List
              dataSource={suggestions}
              renderItem={(item) => (
                <List.Item
                  style={{ cursor: 'pointer', padding: '8px 12px' }}
                  onClick={() => handleSuggestion(item.text)}
                >
                  <div
                    style={{ fontSize: 13, color: '#555', transition: 'color 0.2s' }}
                    onMouseEnter={e => e.target.style.color = '#1677ff'}
                    onMouseLeave={e => e.target.style.color = '#555'}
                  >
                    {item.text}
                  </div>
                </List.Item>
              )}
            />
          </Card>

          {/* RAG 系统说明 */}
          <Card
            title={<span><DatabaseOutlined style={{ color: '#722ed1' }} /> 系统能力</span>}
            style={{
              background: 'linear-gradient(135deg, #f9f0ff 0%, #f0f5ff 100%)',
              border: '1px solid #d3adf7',
              marginBottom: 16,
            }}
          >
            <div style={{ fontSize: 12, lineHeight: 2, color: '#555' }}>
              <div>🔍 <strong>实体识别</strong></div>
              <div style={{ color: '#999', marginLeft: 20 }}>自动提取城市、岗位、技能</div>

              <div style={{ marginTop: 8 }}>📊 <strong>数据库检索</strong></div>
              <div style={{ color: '#999', marginLeft: 20 }}>查询 {messages.length > 0 ? '招聘数据' : '...'} 库获取真实岗位</div>

              <div style={{ marginTop: 8 }}>🧠 <strong>AI 分析生成</strong></div>
              <div style={{ color: '#999', marginLeft: 20 }}>基于真实数据生成专业回答</div>

              <div style={{ marginTop: 8 }}>📋 <strong>结论可追溯</strong></div>
              <div style={{ color: '#999', marginLeft: 20 }}>每条回答标注数据来源和命中率</div>
            </div>

            <div style={{
              marginTop: 16, padding: 10, background: '#fff', borderRadius: 6,
              border: '1px solid #e8e8e8', fontSize: 11, fontFamily: 'monospace', color: '#333',
              lineHeight: 1.8,
            }}>
              <div style={{ color: '#1677ff', fontWeight: 600, marginBottom: 4 }}>RAG 处理流程:</div>
              用户提问<br />
              → <span style={{ color: '#fa8c16' }}>实体提取</span>（城市/岗位/技能）<br />
              → <span style={{ color: '#52c41a' }}>数据库检索</span>（SQL查询）<br />
              → <span style={{ color: '#722ed1' }}>上下文注入</span>（System Prompt）<br />
              → <span style={{ color: '#1677ff' }}>AI 生成回答</span>
            </div>
          </Card>

          {/* 使用提示 */}
          <Card
            title={<span>💡 使用提示</span>}
            style={{ marginBottom: 16 }}
          >
            <Paragraph style={{ fontSize: 12, color: '#666', marginBottom: 4 }}>
              • 越具体的提问，检索越精准
            </Paragraph>
            <Paragraph style={{ fontSize: 12, color: '#666', marginBottom: 4 }}>
              • 可以追问和深入探讨
            </Paragraph>
            <Paragraph style={{ fontSize: 12, color: '#666', marginBottom: 4 }}>
              • 回答中的数据均来自真实招聘库
            </Paragraph>
            <Paragraph style={{ fontSize: 12, color: '#666', marginBottom: 0 }}>
              • 查看每条回复底部的检索元数据
            </Paragraph>
          </Card>

          <div style={{
            padding: 12, background: '#fff7e6', borderRadius: 8,
            border: '1px solid #ffd591',
          }}>
            <Paragraph style={{ fontSize: 11, color: '#ad8b00', marginBottom: 0 }}>
              ⚠️ 当前为离线模式（RAG检索 + 模板生成）。设置 DEEPSEEK_API_KEY 环境变量启用 DeepSeek AI 深度分析。
            </Paragraph>
          </div>
        </Col>
      </Row>
    </div>
  )
}
