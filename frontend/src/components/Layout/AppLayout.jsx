import React, { useState } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout, Menu, theme } from 'antd'
import {
  DashboardOutlined,
  ExperimentOutlined,
  RiseOutlined,
  DollarOutlined,
  FireOutlined,
  IdcardOutlined,
  RobotOutlined,
  UnorderedListOutlined,
  ClusterOutlined,
  FundOutlined,
} from '@ant-design/icons'

const { Header, Sider, Content } = Layout

const menuItems = [
  { key: '/dashboard', icon: <DashboardOutlined />, label: '数据概览' },
  { key: '/insights', icon: <ExperimentOutlined />, label: '研究发现' },
  { key: '/market-analysis', icon: <RiseOutlined />, label: '招聘市场分析' },
  { key: '/salary-analysis', icon: <DollarOutlined />, label: '薪资分析' },
  { key: '/skill-analysis', icon: <FireOutlined />, label: '技能热度分析' },
  { key: '/recommend', icon: <IdcardOutlined />, label: '岗位推荐' },
  { key: '/ai-qa', icon: <RobotOutlined />, label: 'AI职业顾问' },
  { key: '/jobs', icon: <UnorderedListOutlined />, label: '岗位数据库' },
  { key: '/architecture', icon: <ClusterOutlined />, label: '系统架构' },
  { key: '/experiments', icon: <FundOutlined />, label: '实验评估' },
]

export default function AppLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { token: themeToken } = theme.useToken()

  const selectedKey = '/' + location.pathname.split('/')[1]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        style={{
          background: 'linear-gradient(180deg, #001529 0%, #002140 100%)',
          boxShadow: '2px 0 8px rgba(0,0,0,0.1)',
        }}
        width={220}
      >
        <div style={{
          height: 64,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          borderBottom: '1px solid rgba(255,255,255,0.1)',
        }}>
          <span style={{
            color: '#fff',
            fontSize: collapsed ? 16 : 18,
            fontWeight: 'bold',
            whiteSpace: 'nowrap',
          }}>
            {collapsed ? '📊' : '📊 招聘分析系统'}
          </span>
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ background: 'transparent', marginTop: 8 }}
        />
      </Sider>
      <Layout>
        <Header style={{
          background: themeToken.colorBgContainer,
          padding: '0 24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: '0 1px 4px rgba(0,0,0,0.05)',
          borderBottom: '1px solid #f0f0f0',
        }}>
          <h2 style={{ margin: 0, color: themeToken.colorTextHeading }}>
            基于AI大模型的招聘市场数据分析与职业推荐系统
          </h2>
        </Header>
        <Content style={{
          margin: 24,
          padding: 24,
          background: themeToken.colorBgContainer,
          borderRadius: themeToken.borderRadius,
          minHeight: 280,
          overflow: 'auto',
        }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
