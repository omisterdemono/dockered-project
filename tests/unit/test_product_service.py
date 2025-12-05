import pytest
from unittest.mock import AsyncMock
from fastapi import HTTPException
from app.application.product_service import ProductService
from app.domain.entities import ProductEntity
from app.schemas.product import ProductCreate, ProductUpdate, BulkPriceUpdateRequest

@pytest.fixture
def mock_repository():
    return AsyncMock()

@pytest.fixture
def product_service(mock_repository):
    return ProductService(mock_repository)

@pytest.fixture
def sample_product():
    return ProductEntity(
        id=1,
        name="Test Product",
        description="Test Description",
        price=100.0,
        stock_quantity=10
    )

@pytest.mark.asyncio
async def test_create_product_success(product_service, mock_repository):
    mock_repository.get_by_name.return_value = None
    mock_repository.create.return_value = ProductEntity(
        id=1,
        name="New Product",
        description="Description",
        price=50.0,
        stock_quantity=5
    )

    product_data = ProductCreate(
        name="New Product",
        description="Description",
        price=50.0,
        stock_quantity=5
    )

    result = await product_service.create_product(product_data)

    assert result.name == "New Product"
    assert result.price == 50.0
    mock_repository.create.assert_called_once()

@pytest.mark.asyncio
async def test_create_product_duplicate_name(product_service, mock_repository, sample_product):
    mock_repository.get_by_name.return_value = sample_product

    product_data = ProductCreate(
        name="Test Product",
        description="Description",
        price=50.0,
        stock_quantity=5
    )

    with pytest.raises(HTTPException) as exc_info:
        await product_service.create_product(product_data)

    assert exc_info.value.status_code == 409
    assert "вже існує" in exc_info.value.detail

@pytest.mark.asyncio
async def test_update_product_success(product_service, mock_repository, sample_product):
    mock_repository.get_by_id.return_value = sample_product
    mock_repository.get_by_name.return_value = None
    mock_repository.update.return_value = ProductEntity(
        id=1,
        name="Updated Name",
        description="Updated description",
        price=150.0,
        stock_quantity=20
    )

    update_data = ProductUpdate(
        name="Updated Name",
        description="Updated description",
        price=150.0,
        stock_quantity=20
    )

    result = await product_service.update_product(1, update_data)

    assert result.name == "Updated Name"
    assert result.price == 150.0
    mock_repository.update.assert_called_once()


@pytest.mark.asyncio
async def test_update_product_duplicate_name(product_service, mock_repository, sample_product):
    mock_repository.get_by_id.return_value = sample_product

    # Репозиторій повертає продукт з такою ж назвою, але іншим id
    mock_repository.get_by_name.return_value = ProductEntity(
        id=2,
        name="Existing Name",
        description="Another",
        price=99.0,
        stock_quantity=3
    )

    update_data = ProductUpdate(name="Existing Name")

    with pytest.raises(HTTPException) as exc_info:
        await product_service.update_product(1, update_data)

    assert exc_info.value.status_code == 409
    assert "вже існує" in exc_info.value.detail

    mock_repository.get_by_id.assert_called_once_with(1)
    mock_repository.get_by_name.assert_called_once_with("Existing Name")



@pytest.mark.asyncio
async def test_get_product_success(product_service, mock_repository, sample_product):
    mock_repository.get_by_id.return_value = sample_product

    result = await product_service.get_product(1)

    assert result.id == 1
    assert result.name == "Test Product"
    mock_repository.get_by_id.assert_called_once_with(1)

@pytest.mark.asyncio
async def test_get_product_not_found(product_service, mock_repository):
    mock_repository.get_by_id.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await product_service.get_product(999)

    assert exc_info.value.status_code == 404

@pytest.mark.asyncio
async def test_reduce_stock_success(product_service, mock_repository, sample_product):
    mock_repository.get_by_id.return_value = sample_product
    mock_repository.update.return_value = sample_product

    result = await product_service.reduce_stock(1, 5)

    assert result.stock_quantity == 5
    mock_repository.update.assert_called_once()

@pytest.mark.asyncio
async def test_reduce_stock_insufficient(product_service, mock_repository, sample_product):
    mock_repository.get_by_id.return_value = sample_product

    with pytest.raises(HTTPException) as exc_info:
        await product_service.reduce_stock(1, 20)

    assert exc_info.value.status_code == 400
    assert "Недостатня кількість" in exc_info.value.detail

@pytest.mark.asyncio
async def test_bulk_update_prices_success(product_service, mock_repository, sample_product):
    request_data = BulkPriceUpdateRequest(
    product_ids=[1],
    price_change_percent=10
    )

    mock_repository.get_many_by_ids.return_value = [sample_product]

    updated_product = ProductEntity(**sample_product.__dict__)

    updated_product.price = sample_product.price * 1.1
    mock_repository.bulk_update.return_value = [updated_product]

    result = await product_service.bulk_update_prices(request_data)

    assert len(result) == 1
    assert result[0].price == updated_product.price
    mock_repository.bulk_update.assert_called_once()

@pytest.mark.asyncio
async def test_bulk_update_prices_not_found(product_service, mock_repository):
    mock_repository.get_many_by_ids.return_value = []

    request_data = BulkPriceUpdateRequest(
    product_ids=[1, 2],
    price_change_percent=20
)


    with pytest.raises(HTTPException) as exc:
        await product_service.bulk_update_prices(request_data)

    assert exc.value.status_code == 404
    assert "не знайдено" in exc.value.detail.lower()

@pytest.mark.asyncio
async def test_filter_by_name_success(product_service, mock_repository, sample_product):
    mock_repository.get_all_with_filters.return_value = [sample_product]

    result = await product_service.get_all_products(name="test")

    assert len(result) == 1
    assert result[0].name == sample_product.name
    mock_repository.get_all_with_filters.assert_called_once_with(
        min_price=None,
        min_quantity=None,
        name="test",
        skip=0,
        limit=100
    )

@pytest.mark.asyncio
async def test_filter_by_name_empty(product_service, mock_repository):
    mock_repository.get_all_with_filters.return_value = []

    result = await product_service.get_all_products(name="unknown")

    assert result == []
    mock_repository.get_all_with_filters.assert_called_once()
