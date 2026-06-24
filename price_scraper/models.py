"""
数据模型定义 - 商品信息数据结构
"""

from dataclasses import dataclass, field, asdict
from typing import Optional, List
from datetime import datetime
import hashlib


@dataclass
class Product:
    """商品数据模型"""
    platform: str
    product_id: str
    name: str
    price: float
    original_price: Optional[float] = None
    sales: int = 0
    shop_name: str = ""
    shop_rating: float = 0.0
    url: str = ""
    image_url: str = ""
    category: str = ""
    brand: str = ""
    description: str = ""
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self):
        if not self.product_id:
            self.product_id = hashlib.md5(
                f"{self.platform}_{self.name}_{self.shop_name}".encode()
            ).hexdigest()[:16]

    @property
    def discount(self) -> float:
        """计算折扣率"""
        if self.original_price and self.original_price > 0:
            return round((1 - self.price / self.original_price) * 100, 1)
        return 0.0

    @property
    def price_per_sales_ratio(self) -> float:
        """价格销量比（性价比参考指标之一）"""
        if self.sales > 0:
            return round(self.price / self.sales, 4)
        return float('inf')

    def to_dict(self) -> dict:
        """转换为字典"""
        d = asdict(self)
        d['discount'] = self.discount
        d['price_per_sales_ratio'] = self.price_per_sales_ratio
        return d


@dataclass
class PriceHistory:
    """价格历史记录"""
    product_id: str
    prices: List[dict] = field(default_factory=list)

    def add_price(self, price: float, date: Optional[str] = None):
        """添加价格记录"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        self.prices.append({'date': date, 'price': price})

    @property
    def lowest_price(self) -> float:
        """历史最低价"""
        if not self.prices:
            return 0.0
        return min(p['price'] for p in self.prices)

    @property
    def highest_price(self) -> float:
        """历史最高价"""
        if not self.prices:
            return 0.0
        return max(p['price'] for p in self.prices)

    @property
    def avg_price(self) -> float:
        """历史均价"""
        if not self.prices:
            return 0.0
        return round(sum(p['price'] for p in self.prices) / len(self.prices), 2)


@dataclass
class ComparisonResult:
    """对比结果"""
    keyword: str
    products: List[Product]
    cheapest: Optional[Product] = None
    best_value: Optional[Product] = None
    highest_rated: Optional[Product] = None
    avg_price: float = 0.0
    price_range: tuple = (0.0, 0.0)
    platform_stats: dict = field(default_factory=dict)
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
