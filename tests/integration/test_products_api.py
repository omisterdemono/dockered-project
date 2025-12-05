import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.main import app
from app.infrastructure.database.models import Base
from app.database.session import get_session

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest.fixture
async def test_session_maker(test_engine):
    return async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

@pytest.fixture
async def override_get_session(test_session_maker):
    async def _get_session():
        async with test_session_maker() as session:
            yield session
    app.dependency_overrides[get_session] = _get_session
    yield
    app.dependency_overrides.clear()

@pytest.fixture
async def client(override_get_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_create_product(client):
    response = await client.post(
        "/api/products/",
        json={
            "name": "Test Product",
            "description": "Test Description",
            "price": 99.99,
            "stock_quantity": 10
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Product"
    assert data["price"] == 99.99

@pytest.mark.asyncio
async def test_get_product(client):
    create_response = await client.post(
        "/api/products/",
        json={
            "name": "Product to Get",
            "description": "Description",
            "price": 50.0,
            "stock_quantity": 5
        }
    )
    product_id = create_response.json()["id"]

    response = await client.get(f"/api/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id
    assert data["name"] == "Product to Get"

@pytest.mark.asyncio
async def test_update_product(client):
    create_response = await client.post(
        "/api/products/",
        json={
            "name": "Original Name",
            "description": "Description",
            "price": 100.0,
            "stock_quantity": 10
        }
    )
    product_id = create_response.json()["id"]

    response = await client.patch(
        f"/api/products/{product_id}",
        json={"name": "Updated Name", "price": 150.0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["price"] == 150.0

@pytest.mark.asyncio
async def test_delete_product(client):
    create_response = await client.post(
        "/api/products/",
        json={
            "name": "Product to Delete",
            "description": "Description",
            "price": 50.0,
            "stock_quantity": 5
        }
    )
    product_id = create_response.json()["id"]

    response = await client.delete(f"/api/products/{product_id}")
    assert response.status_code == 204

    get_response = await client.get(f"/api/products/{product_id}")
    assert get_response.status_code == 404

@pytest.mark.asyncio
async def test_reduce_stock(client):
    create_response = await client.post(
        "/api/products/",
        json={
            "name": "Product with Stock",
            "description": "Description",
            "price": 50.0,
            "stock_quantity": 20
        }
    )
    product_id = create_response.json()["id"]

    response = await client.post(
        f"/api/products/{product_id}/reduce-stock?quantity=5"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["stock_quantity"] == 15

@pytest.mark.asyncio
async def test_bulk_price_update_success(client):
    p1 = await client.post("/api/products/", json={
        "name": "Bulk1", "description": "Desc", "price": 100, "stock_quantity": 10
    })
    p2 = await client.post("/api/products/", json={
        "name": "Bulk2", "description": "Desc", "price": 200, "stock_quantity": 20
    })

    id1 = p1.json()["id"]
    id2 = p2.json()["id"]

    response = await client.post(
        "/api/products/bulk-update-prices",
        json={"product_ids": [id1, id2], "price_change_percent": 10}
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

    updated_prices = {item["id"]: item["price"] for item in data}
    assert updated_prices[id1] == 110
    assert updated_prices[id2] == 220

@pytest.mark.asyncio
async def test_bulk_price_update_error_nonexistent_id(client):
    p = await client.post("/api/products/", json={
        "name": "RealProduct", "description": "Desc", "price": 100, "stock_quantity": 10
    })
    real_id = p.json()["id"]

    response = await client.post(
        "/api/products/bulk-update-prices",
        json={"product_ids": [real_id, 9999], "price_change_percent": 15}
    )

    assert response.status_code in (400, 404)

@pytest.mark.asyncio
async def test_filter_products_by_name_success(client):
    await client.post("/api/products/", json={
        "name": "Phone Case", "description": "Desc", "price": 10, "stock_quantity": 5
    })
    await client.post("/api/products/", json={
        "name": "Phone Charger", "description": "Desc", "price": 20, "stock_quantity": 5
    })
    await client.post("/api/products/", json={
        "name": "Laptop Bag", "description": "Desc", "price": 30, "stock_quantity": 5
    })

    response = await client.get("/api/products/?name=phone")
    assert response.status_code == 200

    data = response.json()
    names = [item["name"].lower() for item in data]

    assert "phone case" in names
    assert "phone charger" in names
    assert all("phone" in n for n in names)
    assert len(data) == 2

@pytest.mark.asyncio
async def test_filter_products_by_name_no_results(client):
    await client.post("/api/products/", json={
        "name": "Mouse", "description": "Desc", "price": 10, "stock_quantity": 5
    })

    response = await client.get("/api/products/?name=xyz")
    assert response.status_code == 200

    data = response.json()
    assert data == []
