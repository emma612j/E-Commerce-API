from .auth_routes import router as auth_router
from .product_routes import router as product_router
from .order_routes import router as order_router

__all__ = ["auth_router", "product_router", "order_router"]
