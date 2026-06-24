"""
价格分析与对比模块 - 排序、统计、性价比推荐
"""

from typing import List, Tuple, Dict
from collections import defaultdict
from .models import Product, ComparisonResult


def sort_by_price(products: List[Product], ascending: bool = True) -> List[Product]:
    """按价格排序"""
    return sorted(products, key=lambda p: p.price, reverse=not ascending)


def sort_by_sales(products: List[Product], descending: bool = True) -> List[Product]:
    """按销量排序"""
    return sorted(products, key=lambda p: p.sales, reverse=descending)


def sort_by_rating(products: List[Product], descending: bool = True) -> List[Product]:
    """按店铺评分排序"""
    return sorted(products, key=lambda p: p.shop_rating, reverse=descending)


def calculate_value_score(
    product: Product,
    avg_price: float,
    max_sales: int,
    weight_price: float = 0.4,
    weight_sales: float = 0.3,
    weight_rating: float = 0.3
) -> float:
    """
    计算性价比综合得分
    得分越高，性价比越高
    """
    price_score = max(0, 1 - product.price / max(avg_price * 1.5, 1)) * 100
    sales_score = (product.sales / max(max_sales, 1)) * 100
    rating_score = (product.shop_rating / 5.0) * 100

    total_score = (
        price_score * weight_price +
        sales_score * weight_sales +
        rating_score * weight_rating
    )
    return round(total_score, 2)


def find_cheapest(products: List[Product]) -> Product:
    """找到价格最低的商品"""
    return min(products, key=lambda p: p.price)


def find_best_value(products: List[Product]) -> Tuple[Product, float]:
    """找到性价比最高的商品"""
    if not products:
        raise ValueError("商品列表为空")

    avg_price = sum(p.price for p in products) / len(products)
    max_sales = max(p.sales for p in products) if products else 1

    best_product = None
    best_score = -1

    for p in products:
        score = calculate_value_score(p, avg_price, max_sales)
        if score > best_score:
            best_score = score
            best_product = p

    return best_product, best_score


def find_highest_rated(products: List[Product]) -> Product:
    """找到店铺评分最高的商品"""
    return max(products, key=lambda p: p.shop_rating)


def calculate_platform_stats(products: List[Product]) -> Dict[str, dict]:
    """计算各平台统计数据"""
    platform_products = defaultdict(list)
    for p in products:
        platform_products[p.platform].append(p)

    stats = {}
    for platform, plist in platform_products.items():
        prices = [p.price for p in plist]
        stats[platform] = {
            'count': len(plist),
            'avg_price': round(sum(prices) / len(prices), 2) if prices else 0,
            'min_price': min(prices) if prices else 0,
            'max_price': max(prices) if prices else 0,
            'avg_rating': round(sum(p.shop_rating for p in plist) / len(plist), 2) if plist else 0,
            'total_sales': sum(p.sales for p in plist),
        }
    return stats


def generate_comparison(keyword: str, products: List[Product]) -> ComparisonResult:
    """
    生成完整的对比结果
    """
    if not products:
        return ComparisonResult(
            keyword=keyword,
            products=[],
            avg_price=0.0,
            price_range=(0.0, 0.0),
        )

    sorted_products = sort_by_price(products)
    cheapest = find_cheapest(products)
    best_value_product, best_value_score = find_best_value(products)
    highest_rated = find_highest_rated(products)

    prices = [p.price for p in products]
    avg_price = round(sum(prices) / len(prices), 2)
    price_range = (min(prices), max(prices))

    platform_stats = calculate_platform_stats(products)

    for p in sorted_products:
        p.value_score = calculate_value_score(p, avg_price, max(p.sales for p in products))

    result = ComparisonResult(
        keyword=keyword,
        products=sorted_products,
        cheapest=cheapest,
        best_value=best_value_product,
        highest_rated=highest_rated,
        avg_price=avg_price,
        price_range=price_range,
        platform_stats=platform_stats,
    )

    return result


def get_price_distribution(products: List[Product], bins: int = 10) -> Dict[str, int]:
    """获取价格分布直方图数据"""
    if not products:
        return {}

    prices = [p.price for p in products]
    min_p, max_p = min(prices), max(prices)
    if min_p == max_p:
        return {f"{min_p:.0f}": len(prices)}

    bin_size = (max_p - min_p) / bins
    distribution = {}

    for i in range(bins):
        low = min_p + i * bin_size
        high = min_p + (i + 1) * bin_size
        count = sum(1 for p in prices if low <= p < high)
        if i == bins - 1:
            count = sum(1 for p in prices if low <= p <= high)
        key = f"{low:.0f}-{high:.0f}"
        distribution[key] = count

    return distribution
