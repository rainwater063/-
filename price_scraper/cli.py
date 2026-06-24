"""
命令行工具 (CLI)
"""

import click
import json
import sys
from datetime import datetime
from .service import search_and_analyze, get_supported_platforms
from .visualizer import generate_all_charts
from .models import ComparisonResult


def print_header(title: str):
    """打印标题栏"""
    click.echo()
    click.echo("=" * 80)
    click.echo(f"  {title}")
    click.echo("=" * 80)


def print_product_table(products, limit: int = 20):
    """以表格形式打印商品列表"""
    if not products:
        click.echo("  暂无商品数据")
        return

    display_products = products[:limit]

    click.echo()
    header = f"{'#':<4} {'平台':<8} {'价格':<10} {'原价':<10} {'折扣':<8} {'销量':<10} {'评分':<8} {'店铺'}"
    click.echo(header)
    click.echo("-" * 80)

    for i, p in enumerate(display_products, 1):
        price_str = f"¥{p.price:.2f}"
        original_str = f"¥{p.original_price:.2f}" if p.original_price else "-"
        discount_str = f"{p.discount:.1f}%" if p.discount > 0 else "-"
        sales_str = f"{p.sales:,}"
        rating_str = f"{p.shop_rating:.2f}"
        shop_str = p.shop_name[:15] if len(p.shop_name) > 15 else p.shop_name

        click.echo(
            f"{i:<4} {p.platform:<8} {price_str:<10} {original_str:<10} "
            f"{discount_str:<8} {sales_str:<10} {rating_str:<8} {shop_str}"
        )

    if len(products) > limit:
        click.echo(f"\n  ... 共 {len(products)} 个商品，仅显示前 {limit} 个")


def print_platform_stats(stats: dict):
    """打印平台统计"""
    if not stats:
        return

    click.echo()
    click.echo("  【各平台统计】")
    click.echo(f"  {'平台':<10} {'商品数':<8} {'均价':<12} {'最低价':<12} {'最高价':<12} {'平均评分':<10} {'总销量'}")
    click.echo("  " + "-" * 75)

    for platform, s in stats.items():
        click.echo(
            f"  {platform:<10} {s['count']:<8} ¥{s['avg_price']:<11.2f} "
            f"¥{s['min_price']:<11.2f} ¥{s['max_price']:<11.2f} "
            f"{s['avg_rating']:<10.2f} {s['total_sales']:,}"
        )


def print_recommendations(result: ComparisonResult):
    """打印推荐结果"""
    click.echo()
    click.echo("  🏆 推荐榜单")
    click.echo("  " + "-" * 60)

    if result.cheapest:
        click.echo(f"  💰 最低价: ¥{result.cheapest.price:.2f}")
        click.echo(f"     商品: {result.cheapest.name[:50]}")
        click.echo(f"     平台: {result.cheapest.platform} | 店铺: {result.cheapest.shop_name}")
        click.echo()

    if result.best_value:
        click.echo(f"  ⭐ 性价比之王")
        click.echo(f"     商品: {result.best_value.name[:50]}")
        click.echo(f"     价格: ¥{result.best_value.price:.2f} | 平台: {result.best_value.platform}")
        click.echo(f"     销量: {result.best_value.sales:,} | 评分: {result.best_value.shop_rating:.2f}")
        click.echo()

    if result.highest_rated:
        click.echo(f"  👍 最高评分: {result.highest_rated.shop_rating:.2f}分")
        click.echo(f"     商品: {result.highest_rated.name[:50]}")
        click.echo(f"     平台: {result.highest_rated.platform} | 店铺: {result.highest_rated.shop_name}")
        click.echo()

    click.echo(f"  📊 价格区间: ¥{result.price_range[0]:.2f} ~ ¥{result.price_range[1]:.2f}")
    click.echo(f"  📈 平均价格: ¥{result.avg_price:.2f}")
    click.echo(f"  📦 商品总数: {len(result.products)} 件")


@click.group()
@click.version_option(version='1.0.0', prog_name='price-scraper')
def cli():
    """电商商品价格自动化采集与对比工具"""
    pass


@cli.command()
def platforms():
    """列出支持的电商平台"""
    print_header("支持的电商平台")
    plats = get_supported_platforms()
    for i, p in enumerate(plats, 1):
        click.echo(f"  {i}. {p}")
    click.echo()


@cli.command()
@click.argument('keyword')
@click.option('--platforms', '-p', default=None, help='指定平台，逗号分隔（如: jd,taobao,pdd）')
@click.option('--page-size', '-n', default=20, help='每个平台采集数量（默认20）')
@click.option('--limit', '-l', default=20, help='显示结果数量（默认20）')
@click.option('--sort', 'sort_by', default='price', type=click.Choice(['price', 'sales', 'rating']),
              help='排序方式（默认价格）')
@click.option('--json', 'output_json', is_flag=True, help='以JSON格式输出')
@click.option('--real', is_flag=True, help='使用真实采集（默认使用模拟数据）')
def search(keyword, platforms, page_size, limit, sort_by, output_json, real):
    """
    按关键词搜索并对比商品价格

    KEYWORD: 搜索关键词
    """
    use_mock = not real

    if platforms:
        platform_list = [p.strip() for p in platforms.split(',')]
    else:
        platform_list = None

    print_header(f"商品价格对比 - 关键词: {keyword}")

    with click.progressbar(length=100, label='  采集中...') as bar:
        result = search_and_analyze(
            keyword=keyword,
            platforms=platform_list,
            page_size=page_size,
            use_mock=use_mock,
        )
        bar.update(100)

    if output_json:
        output = {
            'keyword': result.keyword,
            'total': len(result.products),
            'avg_price': result.avg_price,
            'price_range': list(result.price_range),
            'platform_stats': result.platform_stats,
            'cheapest': result.cheapest.to_dict() if result.cheapest else None,
            'best_value': result.best_value.to_dict() if result.best_value else None,
            'products': [p.to_dict() for p in result.products[:limit]],
            'generated_at': result.generated_at,
        }
        click.echo(json.dumps(output, ensure_ascii=False, indent=2))
        return

    print_recommendations(result)
    print_platform_stats(result.platform_stats)

    click.echo()
    sort_label = {'price': '价格从低到高', 'sales': '销量从高到低', 'rating': '评分从高到低'}
    click.echo(f"  📋 商品列表（{sort_label[sort_by]}）")

    if sort_by == 'price':
        sorted_products = sorted(result.products, key=lambda p: p.price)
    elif sort_by == 'sales':
        sorted_products = sorted(result.products, key=lambda p: p.sales, reverse=True)
    else:
        sorted_products = sorted(result.products, key=lambda p: p.shop_rating, reverse=True)

    print_product_table(sorted_products, limit)

    click.echo()
    click.echo("=" * 80)
    click.echo(f"  数据生成时间: {result.generated_at}")
    click.echo("=" * 80)
    click.echo()


@cli.command()
@click.argument('keyword')
@click.option('--platforms', '-p', default=None, help='指定平台，逗号分隔')
@click.option('--page-size', '-n', default=20, help='每个平台采集数量')
@click.option('--output-dir', '-o', default='.', help='图表输出目录')
@click.option('--real', is_flag=True, help='使用真实采集')
def chart(keyword, platforms, page_size, output_dir, real):
    """生成价格对比图表"""
    import os

    use_mock = not real

    if platforms:
        platform_list = [p.strip() for p in platforms.split(',')]
    else:
        platform_list = None

    print_header(f"生成价格图表 - 关键词: {keyword}")

    with click.progressbar(length=100, label='  生成中...') as bar:
        result = search_and_analyze(
            keyword=keyword,
            platforms=platform_list,
            page_size=page_size,
            use_mock=use_mock,
        )
        charts = generate_all_charts(result, output_format="base64")
        bar.update(100)

    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    import base64

    for name, chart_data in charts.items():
        if chart_data and chart_data.startswith('data:image/png;base64,'):
            img_data = base64.b64decode(chart_data.split(',')[1])
            filename = os.path.join(output_dir, f"{keyword}_{name}_{timestamp}.png")
            with open(filename, 'wb') as f:
                f.write(img_data)
            click.echo(f"  ✅ 已生成: {filename}")

    click.echo()
    click.echo(f"  📊 共生成 {len(charts)} 张图表")
    click.echo()


def main():
    """CLI入口函数"""
    cli()


if __name__ == '__main__':
    main()
