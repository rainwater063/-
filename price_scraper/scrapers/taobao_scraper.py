"""
淘宝采集器
"""

import random
from typing import List
from ..models import Product
from . import BaseScraper


class TaobaoScraper(BaseScraper):
    """淘宝/天猫采集器"""

    platform_name = "淘宝"

    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Product]:
        if self.use_mock:
            return self._mock_search(keyword, page, page_size)
        return self._real_search(keyword, page, page_size)

    def _mock_search(self, keyword: str, page: int, page_size: int) -> List[Product]:
        products = []
        base_prices = {
            "手机": 2800,
            "笔记本": 4800,
            "耳机": 250,
            "电视": 2300,
            "冰箱": 2800,
            "洗衣机": 1800,
            "空调": 3200,
            "运动鞋": 450,
            "T恤": 80,
            "口红": 180,
        }

        base_price = 0
        for key, val in base_prices.items():
            if key in keyword:
                base_price = val
                break
        if base_price == 0:
            base_price = random.randint(80, 1800)

        shop_names = [
            "天猫官方旗舰店",
            "淘宝金牌卖家店",
            "品牌直营旗舰店",
            "淘宝企业店铺",
            "天猫超市官方店",
            "淘宝品质老店",
            "天猫国际自营店",
            "淘宝达人推荐店",
        ]

        brands = ["华为", "小米", "苹果", "OPPO", "vivo", "三星", "荣耀", "红米", "一加", "realme"]
        brand = random.choice(brands)

        for i in range(page_size):
            price_variation = random.uniform(-0.25, 0.35)
            price = round(base_price * (1 + price_variation), 2)
            original_price = round(price * random.uniform(1.1, 1.4), 2)

            product = Product(
                platform="淘宝",
                product_id=f"TB_{keyword}_{page}_{i}",
                name=f"{brand} {keyword} 旗舰款 官方正品 全国联保",
                price=price,
                original_price=original_price,
                sales=random.randint(500, 150000),
                shop_name=random.choice(shop_names),
                shop_rating=round(random.uniform(4.3, 4.9), 2),
                url=f"https://item.taobao.com/item.htm?id={random.randint(100000000000, 999999999999)}",
                image_url=f"https://img.alicdn.com/imgextra/i{random.randint(1, 4)}/O1CN01{random.randint(100000, 999999)}ABCDE_{random.randint(100000, 999999)}.jpg",
                category=keyword,
                brand=brand,
            )
            products.append(product)

        return products
