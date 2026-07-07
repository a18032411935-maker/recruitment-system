"""
AI 职业规划问答 API 路由
"""
from flask import Blueprint, request, jsonify, Response, stream_with_context
from services.ai_qa import AIQAService
import json

ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

ai_service = AIQAService()


@ai_bp.route('/chat', methods=['POST'])
def chat():
    """AI 对话接口"""
    data = request.json
    if not data or 'message' not in data:
        return jsonify({'code': 400, 'message': '请提供消息'}), 400

    user_message = data['message']
    history = data.get('history', [])

    result = ai_service.chat(user_message, history)
    return jsonify({
        'code': 200 if result.get('success') else 500,
        'data': {
            'response': result['response'],
            'source': result.get('source', 'local'),
            'process_detail': result.get('process_detail', {}),
        }
    })


@ai_bp.route('/chat/stream', methods=['POST'])
def chat_stream():
    """AI 流式对话 (SSE)"""
    data = request.json
    if not data or 'message' not in data:
        return jsonify({'code': 400, 'message': '请提供消息'}), 400

    user_message = data['message']
    history = data.get('history', [])

    def generate():
        result = ai_service.chat(user_message, history)
        response_text = result.get('response', '')
        pd = result.get('process_detail', {})

        # 先发送检索元数据
        yield f"data: {json.dumps({'process_detail': pd}, ensure_ascii=False)}\n\n"

        # 模拟流式输出（逐句发送）
        sentences = response_text.replace('\n\n', '\n').split('\n')
        for sentence in sentences:
            if sentence.strip():
                yield f"data: {json.dumps({'content': sentence + '\n'}, ensure_ascii=False)}\n\n"

        yield f"data: {json.dumps({'done': True, 'source': result.get('source', 'local')}, ensure_ascii=False)}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no',
        }
    )


@ai_bp.route('/career-plan', methods=['POST'])
def career_plan():
    """生成职业规划报告"""
    data = request.json
    if not data:
        return jsonify({'code': 400, 'message': '请提供个人信息'}), 400

    skills = data.get('skills', [])
    experience = data.get('experience', '')
    education = data.get('education', '')
    target = data.get('target', '')

    prompt = f"""请为以下用户制定一份详细的职业规划报告：

用户背景：
- 技能：{', '.join(skills) if skills else '未提供'}
- 工作经验：{experience or '未提供'}
- 学历：{education or '未提供'}
- 职业目标：{target or '未提供'}

请从以下方面进行分析：
1. 当前竞争力评估
2. 短期目标（6个月-1年）
3. 中期目标（1-3年）
4. 长期目标（3-5年）
5. 技能提升路线图
6. 潜在的机会和风险"""

    result = ai_service.chat(prompt)
    return jsonify({
        'code': 200 if result.get('success') else 500,
        'data': {
            'report': result['response'],
            'source': result.get('source', 'local'),
            'process_detail': result.get('process_detail', {}),
        }
    })


@ai_bp.route('/suggestions', methods=['GET'])
def get_suggestions():
    """获取建议问题模板"""
    suggestions = [
        {'id': 1, 'text': '上海 AI 工程师平均薪资是多少？'},
        {'id': 2, 'text': '大模型工程师需要掌握哪些核心技能？'},
        {'id': 3, 'text': '北京和深圳哪个城市 AI 岗位更多？'},
        {'id': 4, 'text': '数据分析师的职业发展路径是怎样的？'},
        {'id': 5, 'text': '从 Python 开发转行做 AI 需要学习哪些技能？'},
        {'id': 6, 'text': '算法工程师面试应该如何准备？'},
        {'id': 7, 'text': 'NLP 工程师和 CV 工程师哪个薪资更高？'},
        {'id': 8, 'text': '硕士和博士在 AI 行业的薪资差距大吗？'},
    ]
    return jsonify({'code': 200, 'data': suggestions})


@ai_bp.route('/health', methods=['GET'])
def health_check():
    """AI服务健康检查"""
    from services.embedding_service import embedding_service
    emb_stats = embedding_service.get_index_stats()
    model_info = {
        'model_name': embedding_service.MODEL_NAME,
        'model_available': embedding_service._model_available,
        'model_error': embedding_service._model_error,
    }
    return jsonify({
        'code': 200,
        'data': {
            'status': 'ok',
            'api_configured': bool(ai_service.api_key),
            'llm_model': ai_service.model,
            'embedding': {**emb_stats, **model_info},
        }
    })
