from pydantic import BaseModel

class ProductBase(BaseModel):
    sku: str
    name: str
    brand: str
    color: str | None = None
    size: str | None = None
    mrp: float
    price: float
    quantity: int

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int

    model_config = {"from_attributes": True}
