import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import AppLayout from './components/Layout/AppLayout'
import DashboardPage from './pages/DashboardPage'
import InsightsPage from './pages/InsightsPage'
import MarketAnalysisPage from './pages/MarketAnalysisPage'
import SalaryAnalysisPage from './pages/SalaryAnalysisPage'
import SkillAnalysisPage from './pages/SkillAnalysisPage'
import RecommendPage from './pages/RecommendPage'
import AIQAPage from './pages/AIQAPage'
import JobListPage from './pages/JobListPage'
import SystemArchitecturePage from './pages/SystemArchitecturePage'
import ExperimentsPage from './pages/ExperimentsPage'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<AppLayout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="insights" element={<InsightsPage />} />
        <Route path="market-analysis" element={<MarketAnalysisPage />} />
        <Route path="salary-analysis" element={<SalaryAnalysisPage />} />
        <Route path="skill-analysis" element={<SkillAnalysisPage />} />
        <Route path="recommend" element={<RecommendPage />} />
        <Route path="ai-qa" element={<AIQAPage />} />
        <Route path="jobs" element={<JobListPage />} />
        <Route path="architecture" element={<SystemArchitecturePage />} />
        <Route path="experiments" element={<ExperimentsPage />} />
      </Route>
    </Routes>
  )
}
