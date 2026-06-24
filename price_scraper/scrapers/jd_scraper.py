"""
京东采集器
"""

import random
from typing import List
from ..models import Product
from . import BaseScraper


class JDScraper(BaseScraper):
    """京东商城采集器"""

    platform_name = "京东"

    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Product]:
        if self.use_mock:
            return self._mock_search(keyword, page, page_size)
        return self._real_search(keyword, page, page_size)

    def _mock_search(self, keyword: str, page: int, page_size: int) -> List[Product]:
        products = []
        base_prices = {
            "手机": 3000,
            "笔记本": 5000,
            "耳机": 300,
            "电视": 2500,
            "冰箱": 3000,
            "洗衣机": 2000,
            "空调": 3500,
            "运动鞋": 500,
            "T恤": 100,
            "口红": 200,
        }

        base_price = 0
        for key, val in base_prices.items():
            if key in keyword:
                base_price = val
                break
        if base_price == 0:
            base_price = random.randint(100, 2000)

        shop_names = [
            "京东自营旗舰店",
            "京东手机官方旗舰店",
            "品牌京东自营店",
            "京东数码专营店",
            "京东家电官方店",
            "京东服饰旗舰店",
            "京东美妆自营店",
            "京东食品专营店",
        ]

        brands = ["华为", "小米", "苹果", "OPPO", "vivo", "三星", "荣耀", "红米", "一加", "realme"]
        brand = random.choice(brands)

        for i in range(page_size):
            price_variation = random.uniform(-0.2, 0.4)
            price = round(base_price * (1 + price_variation), 2)
            original_price = round(price * random.uniform(1.05, 1.3), 2)

            product = Product(
                platform="京东",
                product_id=f"JD_{keyword}_{page}_{i}",
                name=f"{brand} {keyword} 新款升级版 Pro {random.randint(1, 9)}代",
                price=price,
                original_price=original_price,
                sales=random.randint(1000, 100000),
                shop_name=random.choice(shop_names),
                shop_rating=round(random.uniform(4.5, 5.0), 2),
                url=f"https://item.jd.com/{random.randint(1000000, 9999999)}.html",
                image_url=f"https://img14.360buyimg.com/n1/jfs/t{random.randint(1000, 9999)}/{random.randint(100, 999)}/1234567890/123456/abcdef/{random.randint(100000, 999999)}.jpg",
                category=keyword,
                brand=brand,
            )
            products.append(product)

        return products
