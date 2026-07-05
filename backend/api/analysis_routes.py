"""
数据分析 API 路由
"""
from flask import Blueprint, request, jsonify
from services.analysis_service import AnalysisService
from services.insights_service import InsightsService
from services.evaluation import evaluator
from services.statistical_tests import StatisticalTests

analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')


@analysis_bp.route('/overview', methods=['GET'])
def get_overview():
    """数据概览"""
    data = AnalysisService.get_stats_overview()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/salary-distribution', methods=['GET'])
def get_salary_distribution():
    """薪资分布"""
    city = request.args.get('city', '')
    industry = request.args.get('industry', '')
    experience = request.args.get('experience', '')

    data = AnalysisService.get_salary_distribution(
        city=city, industry=industry, experience=experience
    )
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/regional-heat', methods=['GET'])
def get_regional_heat():
    """地区就业热度"""
    data = AnalysisService.get_regional_heat()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/skill-keywords', methods=['GET'])
def get_skill_keywords():
    """技能关键词统计"""
    top = request.args.get('top', 50, type=int)
    data = AnalysisService.get_skill_keywords(top=top)
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/requirement-analysis', methods=['GET'])
def get_requirement_analysis():
    """岗位需求分析"""
    data = AnalysisService.get_requirement_analysis()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/industry-demand', methods=['GET'])
def get_industry_demand():
    """行业需求趋势"""
    data = AnalysisService.get_industry_demand()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    """仪表盘综合数据"""
    data = AnalysisService.get_dashboard_data()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/insights', methods=['GET'])
def get_insights():
    """研究发现与洞察"""
    data = InsightsService.generate()
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/evaluation', methods=['GET'])
def get_evaluation():
    """推荐算法评估指标"""
    data = evaluator.run_full_evaluation(
        num_profiles=int(request.args.get('profiles', 30)),
        k_values=[5, 10, 20],
    )
    return jsonify({'code': 200, 'data': data})


@analysis_bp.route('/statistical-tests', methods=['GET'])
def get_statistical_tests():
    """统计检验"""
    data = StatisticalTests.run_all_tests()
    return jsonify({'code': 200, 'data': data})
