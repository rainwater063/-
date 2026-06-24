"""
数据清洗模块 - 去重、标准化、过滤
"""

import re
from typing import List, Tuple
from difflib import SequenceMatcher
from .models import Product


def clean_price(price_str: str) -> float:
    """清洗价格字符串，提取数值"""
    if not price_str:
        return 0.0
    price_str = str(price_str).strip()
    price_str = re.sub(r'[^\d.]', '', price_str)
    try:
        return float(price_str)
    except ValueError:
        return 0.0


def clean_sales(sales_str: str) -> int:
    """清洗销量字符串，转换为整数"""
    if not sales_str:
        return 0
    sales_str = str(sales_str).strip().lower()
    sales_str = sales_str.replace('+', '')
    sales_str = sales_str.replace('人付款', '').replace('人收货', '')
    sales_str = sales_str.replace('已售', '').replace('销量', '')

    if '万' in sales_str:
        num_str = sales_str.replace('万', '')
        try:
            return int(float(num_str) * 10000)
        except ValueError:
            return 0
    if '千' in sales_str:
        num_str = sales_str.replace('千', '')
        try:
            return int(float(num_str) * 1000)
        except ValueError:
            return 0

    try:
        return int(float(sales_str))
    except ValueError:
        return 0


def clean_rating(rating_str: str) -> float:
    """清洗评分字符串"""
    if not rating_str:
        return 0.0
    rating_str = str(rating_str).strip()
    rating_str = re.sub(r'[^\d.]', '', rating_str)
    try:
        rating = float(rating_str)
        if rating > 5:
            rating = rating / 20 if rating <= 100 else 5.0
        return round(rating, 2)
    except ValueError:
        return 0.0


def normalize_product_name(name: str) -> str:
    """标准化商品名称，用于去重比较"""
    if not name:
        return ''
    name = name.strip().lower()
    name = re.sub(r'[\s\-_/\\|【】\[\]()（）·•.,，。:：;；]', '', name)
    name = re.sub(r'(官方|旗舰店|正品|包邮|新款|热销|爆款|特惠|促销|打折|特价)', '', name)
    return name


def name_similarity(name1: str, name2: str) -> float:
    """计算两个商品名称的相似度"""
    norm1 = normalize_product_name(name1)
    norm2 = normalize_product_name(name2)
    if not norm1 or not norm2:
        return 0.0
    return SequenceMatcher(None, norm1, norm2).ratio()


def deduplicate_products(products: List[Product], threshold: float = 0.85) -> List[Product]:
    """
    商品去重
    基于名称相似度和价格区间判断是否为同款商品
    保留价格最低的
    """
    if not products:
        return []

    unique_products = []
    used_indices = set()

    for i, p1 in enumerate(products):
        if i in used_indices:
            continue

        group = [p1]
        used_indices.add(i)

        for j, p2 in enumerate(products[i + 1:], start=i + 1):
            if j in used_indices:
                continue

            sim = name_similarity(p1.name, p2.name)
            price_diff = abs(p1.price - p2.price) / max(p1.price, p2.price, 0.01)

            if sim >= threshold and price_diff < 0.3:
                group.append(p2)
                used_indices.add(j)

        best = min(group, key=lambda p: p.price)
        unique_products.append(best)

    return unique_products


def filter_invalid_products(products: List[Product]) -> List[Product]:
    """过滤无效商品数据"""
    valid = []
    for p in products:
        if not p.name or not p.name.strip():
            continue
        if p.price <= 0:
            continue
        if not p.url and not p.shop_name:
            continue
        valid.append(p)
    return valid


def clean_products(products: List[Product]) -> List[Product]:
    """完整的数据清洗流程"""
    products = filter_invalid_products(products)
    products = deduplicate_products(products)
    products = sorted(products, key=lambda p: p.price)
    return products


def generate_price_trend(
    current_price: float,
    days: int = 30,
    volatility: float = 0.15
) -> List[dict]:
    """
    生成模拟价格趋势数据
    实际项目中应从历史价格数据库获取
    """
    import random
    from datetime import datetime, timedelta

    trend = []
    base_price = current_price * (1 + random.uniform(-volatility, volatility))

    for i in range(days, -1, -1):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        noise = random.uniform(-volatility, volatility)
        trend_factor = 1 + (i / days) * random.uniform(-0.1, 0.1)
        price = round(base_price * trend_factor * (1 + noise), 2)
        price = max(price, current_price * 0.7)
        trend.append({'date': date, 'price': price})

    trend[-1]['price'] = current_price
    return trend
