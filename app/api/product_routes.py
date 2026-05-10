"""Product routes - CRUD endpoints for products."""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product",
    responses={
        201: {"description": "Product created successfully"},
        400: {"description": "Invalid product data"}
    }
)
def create_product(product_create: ProductCreate, db: Session = Depends(get_db)):
    """
    Create a new product in the catalog.
    
    - **name**: Product name (required)
    - **description**: Optional product description
    - **price**: Price (must be > 0)
    - **stock_quantity**: Available stock
    """
    product = ProductService.create_product(db, product_create)
    return product


@router.get(
    "",
    response_model=list[ProductResponse],
    status_code=status.HTTP_200_OK,
    summary="Get all products",
    responses={200: {"description": "Products retrieved successfully"}}
)
def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all products with pagination.
    
    - **skip**: Number of products to skip (default: 0)
    - **limit**: Maximum number of products to return (default: 100, max: 1000)
    """
    products = ProductService.get_all_products(db, skip, limit)
    return products


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Get product by ID",
    responses={
        200: {"description": "Product found"},
        404: {"description": "Product not found"}
    }
)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID."""
    product = ProductService.get_product_by_id(db, product_id)
    return product


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a product",
    responses={
        200: {"description": "Product updated successfully"},
        404: {"description": "Product not found"},
        422: {"description": "Invalid update data"}
    }
)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a product. Any field can be omitted to leave unchanged.
    
    - **name**: Product name
    - **description**: Product description
    - **price**: Price (must be > 0)
    - **stock_quantity**: Stock quantity (must be >= 0)
    """
    product = ProductService.update_product(db, product_id, product_update)
    return product


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a product",
    responses={
        200: {"description": "Product deleted successfully"},
        404: {"description": "Product not found"}
    }
)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product by ID."""
    result = ProductService.delete_product(db, product_id)
    return result
