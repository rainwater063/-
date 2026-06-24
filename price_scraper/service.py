"""
核心服务模块 - 统一采集、清洗、分析入口
"""

from typing import List, Optional
from .models import Product, ComparisonResult
from .scrapers import ScraperFactory, register_scrapers
from .cleaner import clean_products
from .analyzer import generate_comparison


register_scrapers()


def search_all_platforms(
    keyword: str,
    platforms: Optional[List[str]] = None,
    page_size: int = 20,
    use_mock: bool = True,
    **kwargs
) -> List[Product]:
    """
    从所有指定平台搜索商品
    :param keyword: 搜索关键词
    :param platforms: 平台列表，None表示所有平台
    :param page_size: 每个平台采集数量
    :param use_mock: 是否使用模拟数据
    :return: 原始商品列表
    """
    if platforms is None:
        scrapers = ScraperFactory.get_all_scrapers(use_mock=use_mock, **kwargs)
    else:
        scrapers = [ScraperFactory.get_scraper(p, use_mock=use_mock, **kwargs) for p in platforms]

    all_products = []
    for scraper in scrapers:
        try:
            products = scraper.search(keyword, page_size=page_size)
            all_products.extend(products)
        except Exception as e:
            print(f"[{scraper.platform_name}] 采集失败: {e}")

    return all_products


def search_and_analyze(
    keyword: str,
    platforms: Optional[List[str]] = None,
    page_size: int = 20,
    use_mock: bool = True,
    **kwargs
) -> ComparisonResult:
    """
    搜索并分析商品（一站式服务）
    :param keyword: 搜索关键词
    :param platforms: 平台列表
    :param page_size: 每个平台采集数量
    :param use_mock: 是否使用模拟数据
    :return: 对比分析结果
    """
    products = search_all_platforms(keyword, platforms, page_size, use_mock, **kwargs)
    cleaned_products = clean_products(products)
    result = generate_comparison(keyword, cleaned_products)
    return result


def get_supported_platforms() -> List[str]:
    """获取支持的平台列表"""
    return ScraperFactory.get_all_platforms()
