"""
Flask 应用入口
"""
import os
import sys

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flask_cors import CORS
from config import Config
from models import init_db

# 导入工具函数初始化
from utils.text_processor import add_skill_words_to_jieba


def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # 启用CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # 初始化数据库
    init_db(app)

    # 初始化jieba词典
    add_skill_words_to_jieba()

    # 注册API蓝图
    from api.job_routes import job_bp
    from api.analysis_routes import analysis_bp
    from api.recommend_routes import recommend_bp
    from api.ai_routes import ai_bp

    app.register_blueprint(job_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(recommend_bp)
    app.register_blueprint(ai_bp)

    # 根路由
    @app.route('/')
    def index():
        return {
            'name': '招聘市场数据分析与职业推荐系统 API',
            'version': '1.0.0',
            'endpoints': {
                'jobs': '/api/jobs',
                'analysis': '/api/analysis',
                'recommend': '/api/recommend',
                'ai': '/api/ai',
            }
        }

    # 健康检查
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'message': '服务运行正常'}

    return app


# 创建应用实例
app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("  招聘市场数据分析与职业推荐系统")
    print("  Recruitment Market Analysis & Career Recommendation")
    print("=" * 60)
    print()
    print("  后端API服务启动中...")
    print("  访问地址: http://localhost:5000")
    print("  数据采集: POST http://localhost:5000/api/jobs/scrape")
    print()
    print("=" * 60)

    app.run(host='0.0.0.0', port=5000, debug=True)
