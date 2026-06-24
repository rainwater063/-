"""
采集器基类与工厂
"""

from abc import ABC, abstractmethod
from typing import List
from ..models import Product


class BaseScraper(ABC):
    """采集器基类"""

    platform_name: str = "base"

    def __init__(self, use_mock: bool = True, **kwargs):
        self.use_mock = use_mock
        self.kwargs = kwargs

    @abstractmethod
    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Product]:
        """
        按关键词搜索商品
        :param keyword: 搜索关键词
        :param page: 页码
        :param page_size: 每页数量
        :return: 商品列表
        """
        pass

    @abstractmethod
    def _mock_search(self, keyword: str, page: int, page_size: int) -> List[Product]:
        """模拟搜索数据（用于演示和测试）"""
        pass

    def _real_search(self, keyword: str, page: int, page_size: int) -> List[Product]:
        """真实搜索（需根据平台API或页面解析实现）"""
        raise NotImplementedError(
            f"{self.platform_name} 真实采集功能暂未实现，"
            f"请设置 use_mock=True 使用模拟数据，或实现 _real_search 方法"
        )


class ScraperFactory:
    """采集器工厂"""

    _scrapers = {}

    @classmethod
    def register(cls, platform: str, scraper_cls):
        """注册采集器"""
        cls._scrapers[platform.lower()] = scraper_cls

    @classmethod
    def get_scraper(cls, platform: str, **kwargs) -> BaseScraper:
        """获取采集器实例"""
        platform = platform.lower()
        if platform not in cls._scrapers:
            raise ValueError(f"不支持的平台: {platform}，支持的平台: {list(cls._scrapers.keys())}")
        return cls._scrapers[platform](**kwargs)

    @classmethod
    def get_all_platforms(cls) -> List[str]:
        """获取所有支持的平台"""
        return list(cls._scrapers.keys())

    @classmethod
    def get_all_scrapers(cls, **kwargs) -> List[BaseScraper]:
        """获取所有采集器实例"""
        return [cls.get_scraper(p, **kwargs) for p in cls._scrapers.keys()]


def register_scrapers():
    """注册所有采集器"""
    from .jd_scraper import JDScraper
    from .taobao_scraper import TaobaoScraper
    from .pdd_scraper import PDDScraper

    ScraperFactory.register('jd', JDScraper)
    ScraperFactory.register('jingdong', JDScraper)
    ScraperFactory.register('京东', JDScraper)
    ScraperFactory.register('taobao', TaobaoScraper)
    ScraperFactory.register('tb', TaobaoScraper)
    ScraperFactory.register('淘宝', TaobaoScraper)
    ScraperFactory.register('pdd', PDDScraper)
    ScraperFactory.register('pinduoduo', PDDScraper)
    ScraperFactory.register('拼多多', PDDScraper)
