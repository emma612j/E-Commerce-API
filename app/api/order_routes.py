"""Order routes - CRUD endpoints for orders (protected)."""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.core.security import get_current_user
from app.schemas import OrderCreate, OrderUpdate, OrderResponse, OrderDetailResponse
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order (Protected)",
    responses={
        201: {"description": "Order created successfully"},
        400: {"description": "Invalid order data"},
        401: {"description": "Unauthorized - JWT token required"},
        404: {"description": "Product not found"},
        422: {"description": "Insufficient stock"}
    }
)
def create_order(
    order_create: OrderCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new order. PROTECTED - requires valid JWT token.
    
    Pass the JWT token in the Authorization header:
    ```
    Authorization: Bearer <token>
    ```
    
    Body:
    - **items**: List of items (min 1)
        - **product_id**: ID of the product
        - **quantity**: Quantity (must be > 0)
    """
    order = OrderService.create_order(db, current_user["user_id"], order_create)
    return order


@router.get(
    "/my-orders",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="Get my orders (Protected)",
    responses={
        200: {"description": "User's orders retrieved"},
        401: {"description": "Unauthorized - JWT token required"}
    }
)
def get_my_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all orders for the current user. PROTECTED - requires valid JWT token.
    
    - **skip**: Number of orders to skip
    - **limit**: Maximum number of orders to return
    """
    orders = OrderService.get_user_orders(db, current_user["user_id"], skip, limit)
    return orders


@router.get(
    "/{order_id}",
    response_model=OrderDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get order by ID (Protected)",
    responses={
        200: {"description": "Order found"},
        401: {"description": "Unauthorized - JWT token required"},
        404: {"description": "Order not found"}
    }
)
def get_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific order by ID. PROTECTED - requires valid JWT token."""
    order = OrderService.get_order_by_id(db, order_id)
    return order


@router.put(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status (Protected)",
    responses={
        200: {"description": "Order updated"},
        400: {"description": "Invalid status"},
        401: {"description": "Unauthorized - JWT token required"},
        404: {"description": "Order not found"}
    }
)
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update order status. PROTECTED - requires valid JWT token.
    
    Valid statuses: "pending", "completed", "cancelled"
    """
    order = OrderService.update_order_status(db, order_id, order_update)
    return order


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete an order (Protected)",
    responses={
        200: {"description": "Order deleted"},
        401: {"description": "Unauthorized - JWT token required"},
        404: {"description": "Order not found"}
    }
)
def delete_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an order by ID. PROTECTED - requires valid JWT token."""
    result = OrderService.delete_order(db, order_id)
    return result
