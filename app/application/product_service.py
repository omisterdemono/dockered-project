from typing import List, Optional
from fastapi import HTTPException, status
from app.domain.repositories import IProductRepository
from app.domain.entities import ProductEntity
from app.schemas.product import BulkPriceUpdateRequest, ProductCreate, ProductUpdate

class ProductService:
    def __init__(self, repository: IProductRepository):
        self.repository = repository

    async def create_product(self, product_data: ProductCreate) -> ProductEntity:
        existing_product = await self.repository.get_by_name(product_data.name)
        if existing_product:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Товар з назвою '{product_data.name}' вже існує"
            )

        product = ProductEntity(
            id=None,
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            stock_quantity=product_data.stock_quantity
        )
        return await self.repository.create(product)
    

    async def get_product(self, product_id: int) -> ProductEntity:
        product = await self.repository.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар з ID {product_id} не знайдено"
            )
        return product

    async def get_all_products(
        self,
        min_price: Optional[float] = None,
        min_quantity: Optional[int] = None,
        name: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProductEntity]:

        return await self.repository.get_all_with_filters(
            min_price=min_price,
            min_quantity=min_quantity,
            name=name,
            skip=skip,
            limit=limit
        )

    async def update_product(
        self,
        product_id: int,
        product_data: ProductUpdate
    ) -> ProductEntity:
        product = await self.get_product(product_id)

        if product_data.name is not None:
            existing_product = await self.repository.get_by_name(product_data.name)
            if existing_product and existing_product.id != product_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Товар з назвою '{product_data.name}' вже існує"
                )
            product.name = product_data.name

        if product_data.description is not None:
            product.description = product_data.description

        if product_data.price is not None:
            product.price = product_data.price

        if product_data.stock_quantity is not None:
            product.stock_quantity = product_data.stock_quantity

        return await self.repository.update(product)

    async def delete_product(self, product_id: int) -> None:
        await self.get_product(product_id)
        await self.repository.delete(product_id)

    async def reduce_stock(self, product_id: int, quantity: int) -> ProductEntity:
        product = await self.get_product(product_id)

        try:
            product.reduce_stock(quantity)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )

        return await self.repository.update(product)
    
    async def bulk_update_prices(self, data: BulkPriceUpdateRequest) -> List[ProductEntity]:
        if abs(data.price_change_percent) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Зміна ціни не може перевищувати ±50% за одну операцію"
            )

        products = await self.repository.get_many_by_ids(data.product_ids)

        if len(products) != len(data.product_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Деякі продукти не знайдено"
            )

        updated_products: List[ProductEntity] = []

        try:
            for product in products:
                new_price = product.price * (1 + data.price_change_percent / 100)

                if new_price < 1:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Нова ціна продукту '{product.name}' занадто низька ({new_price})"
                    )

                product.price = round(new_price, 2)
                updated_products.append(product)

            return await self.repository.bulk_update(updated_products)

        except Exception:
            raise