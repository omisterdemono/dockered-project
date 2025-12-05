from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_session
from app.infrastructure.repositories.product_repository import ProductRepository
from app.application.product_service import ProductService

async def get_product_repository(
    session: AsyncSession = Depends(get_session)
) -> ProductRepository:
    return ProductRepository(session)

async def get_product_service(
    repository: ProductRepository = Depends(get_product_repository)
) -> ProductService:
    return ProductService(repository)