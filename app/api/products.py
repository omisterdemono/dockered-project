from fastapi import APIRouter, Depends, Query, status
from typing import List, Optional
from app.schemas.product import BulkPriceUpdateRequest, ProductCreate, ProductUpdate, ProductResponse
from app.application.product_service import ProductService
from app.core.dependencies import get_product_service

router = APIRouter(prefix="/products", tags=["products"])

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    service: ProductService = Depends(get_product_service)
):
    return await service.create_product(product)


@router.get("/", response_model=List[ProductResponse])
async def get_products(
    skip: int = Query(default=0, ge=0, description="Кількість продуктів для пропуску"),
    limit: int = Query(default=100, ge=1, le=100, description="Максимальна кількість продуктів"),
    name: Optional[str] = Query(None,min_length=1, description="Назва продукту в базі"),
    min_price: Optional[float] = Query(None, ge=0, description="Відфільтрувати за мінімальною ціною і вище"),
    min_quantity: Optional[int] = Query(None, ge=0, description="Відфільтрувати за мінімальною кількістю і вище"),

    service: ProductService = Depends(get_product_service),
):
    return await service.get_all_products(
        min_price,
        min_quantity,
        name,
        skip,
        limit
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    return await service.get_product(product_id)

@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product: ProductUpdate,
    service: ProductService = Depends(get_product_service)
):
    return await service.update_product(product_id, product)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    await service.delete_product(product_id)

@router.post("/{product_id}/reduce-stock", response_model=ProductResponse)
async def reduce_product_stock(
    product_id: int,
    quantity: int,
    service: ProductService = Depends(get_product_service)
):
    return await service.reduce_stock(product_id, quantity)

@router.post("/bulk-update-prices", response_model=List[ProductResponse])
async def bulk_update_prices(
    data: BulkPriceUpdateRequest,
    service: ProductService = Depends(get_product_service)
):
    return await service.bulk_update_prices(data)