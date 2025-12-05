from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List, Optional
from app.domain.repositories import IProductRepository
from app.domain.entities import ProductEntity
from app.infrastructure.database.models import ProductModel

class ProductRepository(IProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, product: ProductEntity) -> ProductEntity:
        db_product = ProductModel(
            name=product.name,
            description=product.description,
            price=product.price,
            stock_quantity=product.stock_quantity
        )
        self.session.add(db_product)
        await self.session.commit()
        await self.session.refresh(db_product)
        return self._to_entity(db_product)

    async def get_by_id(self, product_id: int) -> Optional[ProductEntity]:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id == product_id)
        )
        db_product = result.scalar_one_or_none()
        return self._to_entity(db_product) if db_product else None

    async def get_by_name(self, name: str) -> Optional[ProductEntity]:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.name == name)
        )
        db_product = result.scalar_one_or_none()
        return self._to_entity(db_product) if db_product else None

    async def get_all_with_filters(
            self,
            min_price: Optional[float] = None,
            min_quantity: Optional[int] = None,
            name: Optional[str] = None,
            skip: int = 0,
            limit: int = 100
        ) -> List[ProductEntity]:
            query = select(ProductModel)

            if min_price is not None:
                query = query.where(ProductModel.price >= min_price)

            if min_quantity is not None:
                query = query.where(ProductModel.stock_quantity >= min_quantity)

            if name is not None:
                query = query.where(ProductModel.name.ilike(f"%{name}%"))

            query = query.offset(skip).limit(limit)

            result = await self.session.execute(query)
            db_products = result.scalars().all()

            return [self._to_entity(p) for p in db_products]

    
    async def get_many_by_ids(self, product_ids: List[int]) -> List[ProductEntity]:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id.in_(product_ids))
        )
        db_products = result.scalars().all()
        return [self._to_entity(p) for p in db_products]

    

    async def update(self, product: ProductEntity) -> ProductEntity:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id == product.id)
        )
        db_product = result.scalar_one_or_none()
        if not db_product:
            raise ValueError(f"Товар з ID {product.id} не знайдено")

        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.stock_quantity = product.stock_quantity

        await self.session.commit()
        await self.session.refresh(db_product)
        return self._to_entity(db_product)

    async def delete(self, product_id: int) -> None:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id == product_id)
        )
        db_product = result.scalar_one_or_none()
        if db_product:
            await self.session.delete(db_product)
            await self.session.commit()

    async def bulk_update(self, products: List[ProductEntity]) -> List[ProductEntity]:
        try:
            for product in products:
                await self.session.execute(
                    update(ProductModel)
                    .where(ProductModel.id == product.id)
                    .values(
                        price=product.price,
                        name=product.name,
                        description=product.description,
                        stock_quantity=product.stock_quantity
                    )
                    .execution_options(synchronize_session=False)
                )

            await self.session.commit()

            updated_ids = [p.id for p in products]

            result = await self.session.execute(
                select(ProductModel).where(ProductModel.id.in_(updated_ids))
            )
            db_products = result.scalars().all()

            return [self._to_entity(p) for p in db_products]

        except Exception:
            await self.session.rollback()
            raise



    @staticmethod
    def _to_entity(model: ProductModel) -> ProductEntity:
        return ProductEntity(
            id=model.id,
            name=model.name,
            description=model.description,
            price=model.price,
            stock_quantity=model.stock_quantity,
            created_at=model.created_at,
            updated_at=model.updated_at
        )