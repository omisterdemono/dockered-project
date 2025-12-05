from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api import products
from app.database.session import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(
    title="Dockerized Product Management API",
    description="API для управління товарами з використанням Docker containers",
    version="1.1.0",
    lifespan=lifespan
)

app.include_router(products.router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Product Management API"}