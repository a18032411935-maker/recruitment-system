"""
AI 职业规划问答服务
RAG (检索增强生成) 架构:
  用户提问 → 数据库检索 → 检索结果注入 System Prompt → DeepSeek/本地生成回答
"""
import json
import os
from models import db
from models.job import Job
from models.skill import Skill
from services.rag_service import RAGService
from sqlalchemy import func


class AIQAService:
    """AI职业规划问答服务（RAG增强版）"""

    SYSTEM_PROMPT = """你是一位资深的职业规划顾问和招聘市场专家。现在是2026年7月5日。

你拥有以下能力：
1. 分析当前招聘市场趋势和热门岗位
2. 根据用户背景提供职业发展建议
3. 解读各行业薪资水平和发展前景
4. 提供技能提升和转型建议
5. 帮助优化简历和面试准备

【重要】回答规则：
- 优先使用对话中提供的数据库检索结果中的真实数据
- 引用数据时给出具体数字（如城市、薪资、岗位数）
- 如果数据库数据不足以回答，如实说明，并结合你的知识补充
- 保持专业、具体、可操作
- 使用友好、鼓励的语气

请用中文回答。"""

    def __init__(self):
        self.api_key = os.environ.get('DEEPSEEK_API_KEY', '')
        if not self.api_key:
            try:
                from config import Config
                self.api_key = Config.DEEPSEEK_API_KEY
            except Exception:
                pass
        self.api_url = 'https://api.deepseek.com/v1/chat/completions'
        self.model = 'deepseek-v4-flash'
        self.use_real_api = bool(self.api_key)

    def _summary_context(self):
        """生成简洁的市场概览（非 RAG 时作为背景）"""
        hot_jobs = db.session.query(
            Job.title, func.count(Job.id)
        ).group_by(Job.title).order_by(func.count(Job.id).desc()).limit(10).all()

        hot_skills = Skill.query.order_by(Skill.frequency.desc()).limit(10).all()

        city_salary = db.session.query(
            Job.city, func.avg(Job.salary_avg)
        ).group_by(Job.city).order_by(func.avg(Job.salary_avg).desc()).limit(5).all()

        return (
            f"当前数据库概览——"
            f"热门岗位 Top 10: {', '.join([f'{t}({c}个)' for t, c in hot_jobs])}; "
            f"热门技能 Top 10: {', '.join([f'{s.name}({s.frequency}次)' for s in hot_skills])}; "
            f"高薪城市 Top 5: {', '.join([f'{c}(均薪{round(float(s),1)}K)' for c, s in city_salary])}"
        )

    def chat(self, user_message, conversation_history=None):
        """
        RAG 增强对话:
        1. 检索数据库获取相关岗位
        2. 将检索结果作为上下文传给 AI
        3. 返回 AI 回答 + 检索元数据
        """
        # Step 1: 数据库检索
        search_result = RAGService.search(user_message)
        search_context = RAGService.build_context(search_result)

        # Step 2: 调用 AI（真实API 或 本地模拟）
        if self.use_real_api:
            ai_result = self._call_deepseek_api(user_message, search_context, conversation_history)
        else:
            ai_result = self._generate_with_rag(user_message, search_result)

        # Step 3: 合并返回
        ai_result['process_detail'] = {
            'method': 'RAG 检索增强生成',
            'db_total': search_result['db_total'],
            'total_hits': search_result['total_hits'],
            'hit_rate': round(
                search_result['total_hits'] / search_result['db_total'] * 100, 1
            ) if search_result['db_total'] > 0 else 0,
            'search_time_ms': search_result['search_time_ms'],
            'filters_applied': search_result['filters_applied'],
            'stats': search_result['stats'],
        }
        return ai_result

    def _call_deepseek_api(self, user_message, search_context, conversation_history=None):
        """调用 DeepSeek API（注入 RAG 上下文）"""
        try:
            import requests

            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
            }

            messages = []

            # System prompt + RAG 检索结果
            summary = self._summary_context()
            system_content = (
                self.SYSTEM_PROMPT + '\n\n' +
                '【市场概览】\n' + summary + '\n\n' +
                search_context
            )
            messages.append({'role': 'system', 'content': system_content})

            if conversation_history:
                for msg in conversation_history[-10:]:
                    messages.append({
                        'role': msg.get('role', 'user'),
                        'content': msg.get('content', '')
                    })

            messages.append({'role': 'user', 'content': user_message})

            data = {
                'model': self.model,
                'messages': messages,
                'max_tokens': 2048,
                'temperature': 0.7,
                'stream': False,
            }

            resp = requests.post(
                self.api_url, headers=headers, json=data, timeout=60
            )

            if resp.status_code == 200:
                result = resp.json()
                return {
                    'success': True,
                    'response': result['choices'][0]['message']['content'],
                    'source': 'deepseek',
                }
            else:
                error_detail = resp.text[:300] if resp.text else 'Unknown error'
                return {
                    'success': False,
                    'response': f'AI服务暂时不可用 (状态码: {resp.status_code}): {error_detail}',
                    'source': 'error',
                }

        except Exception as e:
            return {
                'success': False,
                'response': f'AI服务连接失败: {str(e)}',
                'source': 'error',
            }

    # ==================== 本地 RAG 生成（离线下模拟） ====================

    def _generate_with_rag(self, user_message, search_result):
        """
        离线模式: 基于数据库检索结果生成回答（不用 API）
        不再是模板回复，而是真实地查询 DB 并用数据回答
        """
        sr = search_result
        total = sr['total_hits']
        stats = sr.get('stats', {})
        jobs = sr['matched_jobs']
        filters = sr['filters_applied']

        # 构建数据驱动的回答
        lines = []

        # 检索摘要
        if filters:
            filter_desc = []
            for f in filters:
                label = {'city': '城市', 'job_title': '岗位', 'keyword': '关键词'}.get(f['type'], f['type'])
                filter_desc.append(f"{label}: {', '.join(f['values'])}")
            lines.append(f"📊 我查询了招聘数据库，按照 {'、'.join(filter_desc)} 共检索到 **{total}** 条相关岗位记录。")
        else:
            lines.append(f"📊 我查询了招聘数据库（共 {sr['db_total']} 条记录）。虽然没有精确匹配到具体条件，但这里是一些相关信息：")

        # 统计摘要
        if stats:
            if stats.get('avg_salary'):
                lines.append(f"\n💰 这些岗位的**平均薪资为 {stats['avg_salary']}K/月**"
                           f"（范围 {stats['salary_min']}K ~ {stats['salary_max']}K）。")

            if stats.get('city_distribution'):
                line = "🏙️ **城市分布**："
                line += '、'.join([f"{c['city']}({c['count']}个)" for c in stats['city_distribution']])
                lines.append(line)

            if stats.get('top_titles'):
                line = "📋 **热门岗位**："
                line += '、'.join([f"{t['title']}({t['count']}个)" for t in stats['top_titles']])
                lines.append(line)

        # 样本数据表格
        if jobs:
            lines.append(f"\n📋 **匹配岗位样本** (共 {min(len(jobs), 15)} 条):")
            lines.append("| # | 岗位 | 公司 | 城市 | 薪资 | 经验 | 学历 |")
            lines.append("|---|------|------|------|------|------|------|")
            for i, job in enumerate(jobs[:15]):
                lines.append(
                    f"| {i+1} | {job['title']} | {job['company']} | {job['city']} | "
                    f"{job['salary_min']}-{job['salary_max']}K | {job['experience']} | {job['education']} |"
                )

        # 分析性结论
        lines.append(f"\n---")
        lines.append(f"\n💡 **分析结论**：")
        lines.append(self._analyze_data(user_message, search_result))

        lines.append(f"\n> ℹ️ 当前为离线模式（RAG检索增强，未调用AI API）。设置 DEEPSEEK_API_KEY 环境变量可获得 AI 生成的深度分析。")

        return {
            'success': True,
            'response': '\n'.join(lines),
            'source': 'local',
        }

    def _analyze_data(self, user_message, search_result):
        """基于检索数据生成分析结论"""
        stats = search_result.get('stats', {})
        jobs = search_result['matched_jobs']
        total = search_result['total_hits']

        points = []

        # 薪资分析
        if stats.get('avg_salary') and stats.get('salary_min') and stats.get('salary_max'):
            avg = stats['avg_salary']
            points.append(
                f"• 相关岗位均薪 **{avg}K/月**，区间 {stats['salary_min']}K~{stats['salary_max']}K。"
            )

        # 城市集中度
        if stats.get('city_distribution') and len(stats['city_distribution']) > 0:
            top_city = stats['city_distribution'][0]
            if top_city['count'] > 1:
                pct = round(top_city['count'] / total * 100, 1) if total > 0 else 0
                points.append(f"• 岗位最集中在 **{top_city['city']}**（占比 {pct}%）。")

        # 岗位类型
        if stats.get('top_titles') and len(stats['top_titles']) > 1:
            points.append(
                f"• 需求量大的方向包括：{'、'.join([t['title'] for t in stats['top_titles'][:3]])}。"
            )

        # 经验与学历分布
        if jobs:
            exp_counter = {}
            edu_counter = {}
            for j in jobs:
                exp_counter[j.get('experience', '')] = exp_counter.get(j.get('experience', ''), 0) + 1
                edu_counter[j.get('education', '')] = edu_counter.get(j.get('education', ''), 0) + 1

            top_exp = sorted(exp_counter.items(), key=lambda x: x[1], reverse=True)
            top_edu = sorted(edu_counter.items(), key=lambda x: x[1], reverse=True)

            if top_exp:
                points.append(f"• 经验要求以 **{top_exp[0][0]}** 为主。")
            if top_edu:
                points.append(f"• 学历要求以 **{top_edu[0][0]}** 为主。")

        if not points:
            # 通用建议
            msg_lower = user_message.lower()
            if any(w in msg_lower for w in ['薪资', '工资', '收入']):
                points.append("• 建议关注一线城市岗位，薪资通常高出 40%-80%。")
                points.append("• 具备热门技能（如 AI、大数据）可争取 30%+ 的薪资溢价。")
            elif any(w in msg_lower for w in ['学', '提升', '技能', '转行']):
                points.append("• 建议优先学习市场紧缺技能，通过项目实践积累经验。")
                points.append("• 关注增长率高的方向（AI、云原生、数据分析）。")
            else:
                points.append("• 建议结合具体城市和技能维度进一步筛选。")
                points.append("• 如需更详细分析，请提供更多条件（城市、岗位、经验等）。")

        return '\n'.join(points)

    # ==================== 以下为旧模拟方法（已被 RAG 替代，保留兼容） ====================

    def _career_switch_advice(self, msg):
        hot_jobs = Job.query.order_by(
            func.count(Job.id)
        ).group_by(Job.title).limit(5).all()
        return f"关于职业转型的建议...\n热门方向: {', '.join([j.title for j in hot_jobs])}"

    def _salary_advice(self, msg):
        return "请升级到 RAG 模式获取精确薪资分析。"

    def _skill_advice(self, msg):
        return "请升级到 RAG 模式获取技能分析。"

    def _interview_advice(self, msg):
        return "关于面试准备，建议参考岗位数据库中的真实要求..."

    def _general_advice(self, msg):
        return "你好！我是 AI 职业规划助手。请提出具体问题，我会查询数据库给你最精准的回答。"
