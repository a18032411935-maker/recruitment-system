/**
 * API 请求客户端
 */
const BASE_URL = '/api';

async function request(url, options = {}) {
  const config = {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  };

  let response;
  try {
    response = await fetch(`${BASE_URL}${url}`, config);
  } catch (err) {
    throw new Error('无法连接到后端服务，请确认 Flask 已启动在 http://localhost:5000');
  }

  if (!response.ok) {
    throw new Error(`服务器错误 (${response.status}): ${response.statusText}`);
  }

  let data;
  try {
    data = await response.json();
  } catch (err) {
    const text = await response.text().catch(() => '');
    throw new Error(`后端返回非JSON数据: ${text.slice(0, 200)}`);
  }

  if (data.code !== 200) {
    throw new Error(data.message || '请求失败');
  }

  return data.data;
}

// ==================== 岗位 API ====================
export const jobAPI = {
  getList: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/jobs${query ? '?' + query : ''}`);
  },
  getDetail: (id) => request(`/jobs/${id}`),
  getStats: () => request('/jobs/stats'),
  getFilterOptions: () => request('/jobs/filters'),
  scrape: (count = 500) => request('/jobs/scrape', {
    method: 'POST',
    body: JSON.stringify({ count }),
  }),
};

// ==================== 数据分析 API ====================
export const analysisAPI = {
  getOverview: () => request('/analysis/overview'),
  getDashboard: () => request('/analysis/dashboard'),
  getSalaryDistribution: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/analysis/salary-distribution${query ? '?' + query : ''}`);
  },
  getRegionalHeat: () => request('/analysis/regional-heat'),
  getSkillKeywords: (top = 50) => request(`/analysis/skill-keywords?top=${top}`),
  getRequirementAnalysis: () => request('/analysis/requirement-analysis'),
  getIndustryDemand: () => request('/analysis/industry-demand'),
  getInsights: () => request('/analysis/insights'),
  getEvaluation: (profiles = 30) => request(`/analysis/evaluation?profiles=${profiles}`),
  getStatisticalTests: () => request('/analysis/statistical-tests'),
};

// ==================== 推荐 API ====================
export const recommendAPI = {
  recommend: (profile) => request('/recommend', {
    method: 'POST',
    body: JSON.stringify(profile),
  }),
  getSimilarJobs: (jobId) => request(`/recommend/similar-jobs/${jobId}`),
};

// ==================== AI 问答 API ====================
export const aiAPI = {
  chat: (message, history = []) => request('/ai/chat', {
    method: 'POST',
    body: JSON.stringify({ message, history }),
  }),
  chatStream: (message, history = []) => {
    // SSE流式请求
    return fetch(`${BASE_URL}/ai/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history }),
    });
  },
  getCareerPlan: (profile) => request('/ai/career-plan', {
    method: 'POST',
    body: JSON.stringify(profile),
  }),
  getSuggestions: () => request('/ai/suggestions'),
};
