from datetime import datetime
from typing import Optional

class ProductEntity:
    def __init__(
        self,
        id: Optional[int],
        name: str,
        description: Optional[str],
        price: float,
        stock_quantity: int,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.stock_quantity = stock_quantity
        self.created_at = created_at
        self.updated_at = updated_at

    def reduce_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Кількість має бути більше нуля")
        if self.stock_quantity < quantity:
            raise ValueError(
                f"Недостатня кількість товару. Доступно: {self.stock_quantity}"
            )
        self.stock_quantity -= quantity