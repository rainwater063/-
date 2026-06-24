"""
数据可视化模块 - 价格趋势图、对比图表
支持matplotlib静态图生成和前端Chart.js数据格式输出
"""

import base64
import io
from typing import List, Dict
from .models import Product, ComparisonResult
from .cleaner import generate_price_trend


def generate_price_trend_chart(
    product: Product,
    days: int = 30,
    output_format: str = "base64"
):
    """
    生成单个商品的价格趋势图
    :param product: 商品对象
    :param days: 历史天数
    :param output_format: base64 | data | show
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import rcParams

    rcParams['font.sans-serif'] = ['DejaVu Sans']
    rcParams['axes.unicode_minus'] = False

    trend_data = generate_price_trend(product.price, days)
    dates = [d['date'] for d in trend_data]
    prices = [d['price'] for d in trend_data]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(dates, prices, marker='o', linewidth=2, markersize=4, color='#e74c3c')
    ax.fill_between(dates, prices, alpha=0.1, color='#e74c3c')

    ax.set_xlabel('Date')
    ax.set_ylabel('Price (¥)')
    ax.set_title(f'Price Trend - {product.name[:30]}...')
    ax.grid(True, alpha=0.3)

    tick_interval = max(1, len(dates) // 10)
    ax.set_xticks(range(0, len(dates), tick_interval))
    ax.set_xticklabels([dates[i] for i in range(0, len(dates), tick_interval)], rotation=45)

    ax.axhline(y=min(prices), color='#27ae60', linestyle='--', alpha=0.7, label=f'Lowest: ¥{min(prices):.2f}')
    ax.axhline(y=product.price, color='#e74c3c', linestyle='-', alpha=0.7, label=f'Current: ¥{product.price:.2f}')
    ax.legend()

    plt.tight_layout()

    if output_format == "base64":
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return f"data:image/png;base64,{img_base64}"
    elif output_format == "data":
        plt.close(fig)
        return trend_data
    else:
        plt.show()
        return None


def generate_platform_comparison_chart(
    result: ComparisonResult,
    output_format: str = "base64"
):
    """
    生成各平台价格对比柱状图
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import rcParams

    rcParams['font.sans-serif'] = ['DejaVu Sans']
    rcParams['axes.unicode_minus'] = False

    stats = result.platform_stats
    if not stats:
        return None

    platforms = list(stats.keys())
    avg_prices = [stats[p]['avg_price'] for p in platforms]
    min_prices = [stats[p]['min_price'] for p in platforms]
    max_prices = [stats[p]['max_price'] for p in platforms]

    colors = ['#e74c3c', '#3498db', '#f39c12', '#27ae60', '#9b59b6']

    fig, ax = plt.subplots(figsize=(10, 6))
    x = range(len(platforms))
    width = 0.25

    bars1 = ax.bar([i - width for i in x], min_prices, width, label='Min Price', color='#27ae60', alpha=0.8)
    bars2 = ax.bar(x, avg_prices, width, label='Avg Price', color='#3498db', alpha=0.8)
    bars3 = ax.bar([i + width for i in x], max_prices, width, label='Max Price', color='#e74c3c', alpha=0.8)

    ax.set_xlabel('Platform')
    ax.set_ylabel('Price (¥)')
    ax.set_title(f'Platform Price Comparison - {result.keyword}')
    ax.set_xticks(x)
    ax.set_xticklabels(platforms)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'¥{height:.0f}',
                    ha='center', va='bottom', fontsize=9)

    plt.tight_layout()

    if output_format == "base64":
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return f"data:image/png;base64,{img_base64}"
    elif output_format == "data":
        plt.close(fig)
        return {
            'platforms': platforms,
            'avg_prices': avg_prices,
            'min_prices': min_prices,
            'max_prices': max_prices,
        }
    else:
        plt.show()
        return None


def generate_top10_comparison_chart(
    products: List[Product],
    top_n: int = 10,
    output_format: str = "base64"
):
    """
    生成Top N商品价格对比横向条形图
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import rcParams

    rcParams['font.sans-serif'] = ['DejaVu Sans']
    rcParams['axes.unicode_minus'] = False

    if not products:
        return None

    top_products = products[:top_n]
    top_products = list(reversed(top_products))

    names = [p.name[:25] + '...' if len(p.name) > 25 else p.name for p in top_products]
    prices = [p.price for p in top_products]
    platform_colors = {
        '京东': '#e74c3c',
        '淘宝': '#f39c12',
        '拼多多': '#e67e22',
    }
    colors = [platform_colors.get(p.platform, '#3498db') for p in top_products]

    fig, ax = plt.subplots(figsize=(12, 8))
    bars = ax.barh(names, prices, color=colors, alpha=0.8)

    ax.set_xlabel('Price (¥)')
    ax.set_title(f'Top {len(top_products)} Cheapest Products Comparison')
    ax.grid(True, alpha=0.3, axis='x')

    for bar, product in zip(bars, top_products):
        width = bar.get_width()
        ax.text(width + max(prices) * 0.01, bar.get_y() + bar.get_height() / 2.,
                f'¥{product.price:.2f} ({product.platform})',
                ha='left', va='center', fontsize=9)

    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=color, label=platform, alpha=0.8)
                       for platform, color in platform_colors.items()
                       if any(p.platform == platform for p in top_products)]
    ax.legend(handles=legend_elements, loc='lower right')

    plt.tight_layout()

    if output_format == "base64":
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return f"data:image/png;base64,{img_base64}"
    elif output_format == "data":
        plt.close(fig)
        return {
            'names': [p.name for p in top_products],
            'prices': prices,
            'platforms': [p.platform for p in top_products],
        }
    else:
        plt.show()
        return None


def generate_all_charts(result: ComparisonResult, output_format: str = "base64") -> Dict[str, any]:
    """生成所有图表"""
    charts = {}

    charts['platform_comparison'] = generate_platform_comparison_chart(result, output_format)

    if result.products:
        charts['top10_comparison'] = generate_top10_comparison_chart(result.products, 10, output_format)

        if result.best_value:
            charts['best_value_trend'] = generate_price_trend_chart(result.best_value, 30, output_format)

    return charts
