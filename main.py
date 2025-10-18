import io
import pandas as pd
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Query
from sqlalchemy.orm import Session

import models
import schemas
from database import SessionLocal, engine


models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/upload")
def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Uploads a CSV file, validates its rows, and stores valid products in the database.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a CSV file.")
    
    try:
        contents = file.file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    except Exception:
        raise HTTPException(status_code=400, detail="There was an error processing the CSV file.")

    valid_rows = []
    failed_rows = []

    for index, row in df.iterrows():
        try:
            required_fields = ['sku', 'name', 'brand', 'mrp', 'price']
            if any(pd.isna(row.get(field)) for field in required_fields):
                raise ValueError("Missing required fields")
            if not (row['price'] <= row['mrp']):
                raise ValueError("Price cannot be greater than MRP")
            if not (row.get('quantity', 0) >= 0):
                 raise ValueError("Quantity must be non-negative")

            product_data = schemas.ProductCreate(**row.to_dict())
            

            db_product = db.query(models.Product).filter(models.Product.sku == product_data.sku).first()
            if db_product:
                for var, value in vars(product_data).items():
                    setattr(db_product, var, value) if value else None
                valid_rows.append(product_data.model_dump())
            else:
                db_product = models.Product(**product_data.model_dump())
                db.add(db_product)
                valid_rows.append(product_data.model_dump())

        except Exception as e:
            failed_rows.append({"row": index + 2, "data": row.to_dict(), "error": str(e)})

    db.commit()
    
    return {
        "message": "CSV processed.",
        "valid_rows_count": len(valid_rows),
        "failed_rows_count": len(failed_rows),
        "failed_rows": failed_rows
    }

@app.get("/products", response_model=List[schemas.Product])
def list_products(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Returns a paginated list of all products.
    """
    offset = (page - 1) * limit
    products = db.query(models.Product).offset(offset).limit(limit).all()
    return products


@app.get("/products/search", response_model=List[schemas.Product])
def search_products(
    brand: Optional[str] = None,
    color: Optional[str] = None,
    minPrice: Optional[float] = Query(None, alias="minPrice"),
    maxPrice: Optional[float] = Query(None, alias="maxPrice"),
    db: Session = Depends(get_db)
):
    """
    Searches for products based on optional filter criteria.
    """
    query = db.query(models.Product)
    
    if brand:
        query = query.filter(models.Product.brand.ilike(f"%{brand}%"))
    if color:
        query = query.filter(models.Product.color.ilike(f"%{color}%"))
    if minPrice is not None:
        query = query.filter(models.Product.price >= minPrice)
    if maxPrice is not None:
        query = query.filter(models.Product.price <= maxPrice)
        
    products = query.all()
    return products