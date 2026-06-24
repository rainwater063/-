"""
Flask Web 应用 - 电商价格对比演示网页
"""

from flask import Flask, render_template, request, jsonify
from price_scraper.service import search_and_analyze, get_supported_platforms
from price_scraper.visualizer import (
    generate_platform_comparison_chart,
    generate_top10_comparison_chart,
    generate_price_trend_chart,
)
from price_scraper.cleaner import generate_price_trend

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['JSON_AS_ASCII'] = False


def result_to_dict(result):
    """将对比结果转换为可序列化的字典"""
    return {
        'keyword': result.keyword,
        'total': len(result.products),
        'avg_price': result.avg_price,
        'price_range': list(result.price_range),
        'platform_stats': result.platform_stats,
        'cheapest': result.cheapest.to_dict() if result.cheapest else None,
        'best_value': result.best_value.to_dict() if result.best_value else None,
        'highest_rated': result.highest_rated.to_dict() if result.highest_rated else None,
        'products': [p.to_dict() for p in result.products],
        'generated_at': result.generated_at,
    }


@app.route('/')
def index():
    """首页"""
    platforms = get_supported_platforms()
    return render_template('index.html', platforms=platforms)


@app.route('/api/search', methods=['GET', 'POST'])
def api_search():
    """搜索API"""
    if request.method == 'POST':
        data = request.get_json() or {}
        keyword = data.get('keyword', '').strip()
        platforms = data.get('platforms') or None
        page_size = int(data.get('page_size', 20))
        use_mock = data.get('use_mock', True)
    else:
        keyword = request.args.get('keyword', '').strip()
        platforms_str = request.args.get('platforms', '')
        platforms = platforms_str.split(',') if platforms_str else None
        page_size = int(request.args.get('page_size', 20))
        use_mock = request.args.get('use_mock', 'true').lower() == 'true'

    if not keyword:
        return jsonify({'error': '请输入搜索关键词'}), 400

    try:
        result = search_and_analyze(
            keyword=keyword,
            platforms=platforms,
            page_size=page_size,
            use_mock=use_mock,
        )

        return jsonify({
            'success': True,
            'data': result_to_dict(result),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/chart/platform', methods=['POST'])
def api_chart_platform():
    """平台对比图表数据"""
    data = request.get_json() or {}
    keyword = data.get('keyword', '').strip()
    platforms = data.get('platforms') or None
    page_size = int(data.get('page_size', 20))
    format_type = data.get('format', 'data')

    if not keyword:
        return jsonify({'error': '请输入搜索关键词'}), 400

    result = search_and_analyze(keyword, platforms, page_size)
    chart_data = generate_platform_comparison_chart(result, output_format=format_type)

    return jsonify({'success': True, 'data': chart_data})


@app.route('/api/chart/trend', methods=['POST'])
def api_chart_trend():
    """价格趋势图表数据"""
    data = request.get_json() or {}
    price = float(data.get('price', 0))
    days = int(data.get('days', 30))
    product_name = data.get('name', '')
    format_type = data.get('format', 'data')

    from price_scraper.models import Product
    product = Product(
        platform='',
        product_id='',
        name=product_name,
        price=price,
    )

    if format_type == 'data':
        trend_data = generate_price_trend(price, days)
        return jsonify({'success': True, 'data': trend_data})
    else:
        chart = generate_price_trend_chart(product, days, output_format=format_type)
        return jsonify({'success': True, 'data': chart})


@app.route('/api/demo')
def api_demo():
    """演示数据接口"""
    keyword = "手机"
    result = search_and_analyze(keyword=keyword, page_size=15, use_mock=True)
    return jsonify({
        'success': True,
        'data': result_to_dict(result),
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
