# Product API

A high-performance API for managing a product catalog, built with FastAPI. This application allows for bulk product uploads via CSV, paginated product listings, and advanced search capabilities.

## ✨ Features

*   **Fast & Modern:** Built on **FastAPI** and **Pydantic** for high performance and automatic data validation.
*   **CSV Upload:** Bulk upload products from a CSV file with validation for each row.
*   **Product Management:** Create, update, and list products.
*   **Pagination:** Efficiently browse through large product catalogs.
*   **Dynamic Search:** Filter products by brand, color, and price range.
*   **Database Interaction:** Uses **SQLAlchemy ORM** with a **SQLite** database for easy setup.
*   **Unit Tested:** Core functionalities are covered by unit tests using **Pytest**.
*   **Containerized:** Ready to run with **Docker**.

## 🛠️ Tech Stack

*   **Language:** Python 3.10
*   **Web Framework:** FastAPI
*   **Database:** SQLite
*   **ORM:** SQLAlchemy
*   **Data Validation:** Pydantic
*   **Testing:** Pytest
*   **Containerization:** Docker

## 📂 Project Structure

```
product_api/
├── Dockerfile          # Instructions to build the Docker image
├── README.md           # This file
├── database.py         # SQLAlchemy engine, session, and base class
├── main.py             # FastAPI app and API endpoints
├── models.py           # SQLAlchemy ORM models
├── requirements.txt    # Project dependencies
├── schemas.py          # Pydantic models for data validation
└── tests/
    └── test_main.py    # Unit tests for the API
```

## 🚀 Getting Started

### Prerequisites

*   Python 3.8+
*   Docker (optional, for containerized setup)

### 1. Local Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd product_api
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # On Windows
    python -m venv venv
    venv\Scripts\activate

    # On macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**
    ```bash
    uvicorn main:app --reload
    ```
    The API will be available at `http://127.0.0.1:8000`. You can access the interactive API documentation at `http://127.0.0.1:8000/docs`.

### 2. Docker Setup

1.  **Build the Docker image:**
    ```bash
    docker build -t hvirmani/product-api .
    ```

2.  **Run the Docker container:**
    ```bash
    docker run -p 8000:8000 hvirmani/product-api
    ```
    The API will be available at `http://localhost:8000`.

## 🧪 Running Tests

To run the unit tests, execute the following command in the root directory:

```bash
pytest
```

## 📖 API Documentation

### `POST /upload`

Uploads a CSV file with product data. The server validates each row. If a product with the same `sku` already exists, it will be updated. Otherwise, a new product will be created.

**CSV Columns:** `sku`, `name`, `brand`, `mrp`, `price`, `quantity`, `color`, `size`.

**Request:**
```bash
curl -X POST -F "file=@path/to/your/products.csv" http://127.0.0.1:8000/upload
```

**Response (Success):**
```json
{
    "message": "CSV processed.",
    "valid_rows_count": 10,
    "failed_rows_count": 0,
    "failed_rows": []
}
```

**Response (with Validation Errors):**
```json
{
    "message": "CSV processed.",
    "valid_rows_count": 8,
    "failed_rows_count": 2,
    "failed_rows": [
        {
            "row": 5,
            "data": { "sku": "SKU123", "name": "Product Name", "brand": "Brand Name", "mrp": 100.0, "price": 110.0, "quantity": 10 },
            "error": "Price cannot be greater than MRP"
        },
        {
            "row": 9,
            "data": { "sku": null, "name": "Another Product", "brand": "Another Brand", "mrp": 50.0, "price": 45.0, "quantity": 5 },
            "error": "Missing required fields"
        }
    ]
}
```

### `GET /products`

Lists products with pagination.

**Query Parameters:**
*   `page` (int, optional, default: 1): The page number to retrieve.
*   `limit` (int, optional, default: 10): The number of items per page.

**Request:**
```bash
# Get first page with 10 items
curl http://127.0.0.1:8000/products

# Get second page with 5 items
curl "http://127.0.0.1:8000/products?page=2&limit=5"
```

**Response:**
```json
[
    {
        "sku": "SKU001",
        "name": "Product 1",
        "brand": "Brand A",
        "color": "Red",
        "size": "M",
        "mrp": 50.0,
        "price": 45.0,
        "quantity": 100,
        "id": 1
    }
]
```

### `GET /products/search`

Searches for products based on brand, color, and price range. All parameters are optional.

**Query Parameters:**
*   `brand` (str, optional): Filter by brand name (case-insensitive).
*   `color` (str, optional): Filter by color (case-insensitive).
*   `minPrice` (float, optional): Filter by minimum price.
*   `maxPrice` (float, optional): Filter by maximum price.

**Request:**
```bash
# Search by brand
curl "http://127.0.0.1:8000/products/search?brand=Brand A"

# Search by color and price range
curl "http://127.0.0.1:8000/products/search?color=Red&minPrice=40&maxPrice=50"
```

**Response:**
```json
[
    {
        "sku": "SKU001",
        "name": "Product 1",
        "brand": "Brand A",
        "color": "Red",
        "size": "M",
        "mrp": 50.0,
        "price": 45.0,
        "quantity": 100,
        "id": 1
    }
]
```

