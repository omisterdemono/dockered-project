from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities import ProductEntity

class IProductRepository(ABC):
    @abstractmethod
    async def create(self, product: ProductEntity) -> ProductEntity:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: int) -> Optional[ProductEntity]:
        pass

    @abstractmethod
    async def get_many_by_ids(self, product_ids:list[int]) -> List[ProductEntity]:
        pass

    @abstractmethod
    async def get_by_name(self, name: str) -> Optional[ProductEntity]:
        pass

    @abstractmethod
    async def get_all_with_filters(self, min_price: Optional[float] = None,
        min_quantity: Optional[int] = None,
        name: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[ProductEntity]:
        pass

    @abstractmethod
    async def update(self, product: ProductEntity) -> ProductEntity:
        pass

    @abstractmethod
    async def delete(self, product_id: int) -> None:
        pass

    @abstractmethod
    async def bulk_update(self, products: list[ProductEntity]) -> List[ProductEntity]:
        pass