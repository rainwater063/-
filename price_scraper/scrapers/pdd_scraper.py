"""
拼多多采集器
"""

import random
from typing import List
from ..models import Product
from . import BaseScraper


class PDDScraper(BaseScraper):
    """拼多多采集器"""

    platform_name = "拼多多"

    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Product]:
        if self.use_mock:
            return self._mock_search(keyword, page, page_size)
        return self._real_search(keyword, page, page_size)

    def _mock_search(self, keyword: str, page: int, page_size: int) -> List[Product]:
        products = []
        base_prices = {
            "手机": 2500,
            "笔记本": 4500,
            "耳机": 200,
            "电视": 2000,
            "冰箱": 2500,
            "洗衣机": 1600,
            "空调": 2900,
            "运动鞋": 380,
            "T恤": 60,
            "口红": 150,
        }

        base_price = 0
        for key, val in base_prices.items():
            if key in keyword:
                base_price = val
                break
        if base_price == 0:
            base_price = random.randint(50, 1500)

        shop_names = [
            "拼多多百亿补贴店",
            "品牌官方旗舰店",
            "拼多多专营店",
            "百亿补贴品牌店",
            "拼多多品质店铺",
            "百亿补贴数码店",
            "拼多多生鲜旗舰店",
            "品牌授权专卖店",
        ]

        brands = ["华为", "小米", "苹果", "OPPO", "vivo", "三星", "荣耀", "红米", "一加", "realme"]
        brand = random.choice(brands)

        for i in range(page_size):
            price_variation = random.uniform(-0.3, 0.3)
            price = round(base_price * (1 + price_variation), 2)
            original_price = round(price * random.uniform(1.15, 1.5), 2)

            product = Product(
                platform="拼多多",
                product_id=f"PDD_{keyword}_{page}_{i}",
                name=f"{brand} {keyword} 【百亿补贴】正品保障 假一赔十",
                price=price,
                original_price=original_price,
                sales=random.randint(2000, 200000),
                shop_name=random.choice(shop_names),
                shop_rating=round(random.uniform(4.0, 4.8), 2),
                url=f"https://mobile.yangkeduo.com/goods.html?goods_id={random.randint(1000000000, 9999999999)}",
                image_url=f"https://t00img.yangkeduo.com/goods/images/2024-01-01/{random.randint(100000, 999999)}.jpg",
                category=keyword,
                brand=brand,
            )
            products.append(product)

        return products
