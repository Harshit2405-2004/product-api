import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app, get_db
from database import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def test_upload_valid_csv(db_session):
    csv_content = "sku,name,brand,mrp,price,quantity,color,size\nTEST001,Test Product,Test Brand,100,90,10,Red,M"
    response = client.post(
        "/upload",
        files={"file": ("test.csv", csv_content, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["valid_rows_count"] == 1
    assert data["failed_rows_count"] == 0

def test_upload_invalid_csv_price_gt_mrp(db_session):
    csv_content = "sku,name,brand,mrp,price,quantity\nTEST002,Test Product 2,Test Brand,100,110,10"
    response = client.post(
        "/upload",
        files={"file": ("test_invalid.csv", csv_content, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["valid_rows_count"] == 0
    assert data["failed_rows_count"] == 1
    assert "Price cannot be greater than MRP" in data["failed_rows"][0]["error"]

def test_list_products(db_session):
    csv_content = "sku,name,brand,mrp,price,quantity\nSKU001,Product 1,Brand A,10,5,100\nSKU002,Product 2,Brand B,20,15,50"
    client.post("/upload", files={"file": ("products.csv", csv_content, "text/csv")})

    response = client.get("/products?page=1&limit=1")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["sku"] == "SKU001"

def test_search_products(db_session):
    csv_content = "sku,name,brand,mrp,price,quantity,color\nSKU003,Product 3,Brand C,30,25,10,Blue\nSKU004,Product 4,Brand C,40,35,20,Green"
    client.post("/upload", files={"file": ("products_search.csv", csv_content, "text/csv")})
    
    response = client.get("/products/search?brand=Brand C")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

    response = client.get("/products/search?color=Blue")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["sku"] == "SKU003"

    response = client.get("/products/search?minPrice=30")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["sku"] == "SKU004"
