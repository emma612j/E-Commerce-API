"""Order service layer - Business logic for order operations."""
from sqlalchemy.orm import Session
from app.models import Order, OrderItem, Product
from app.schemas import OrderCreate, OrderUpdate
from app.core import BadRequestException, NotFoundException, UnprocessableEntityException
from app.services.product_service import ProductService


class OrderService:
    """Service for order-related business logic."""
    
    @staticmethod
    def create_order(db: Session, user_id: int, order_create: OrderCreate) -> Order:
        """
        Create a new order with items.
        
        Business Logic:
        - Validates all products exist
        - Checks stock availability
        - Creates order and order items
        - Calculates total price
        - Deducts stock from products
        
        Args:
            db: Database session
            user_id: ID of the user creating the order
            order_create: Order creation schema with items
            
        Returns:
            Created Order object
            
        Raises:
            NotFoundException: If product not found
            UnprocessableEntityException: If stock insufficient
        """
        if not order_create.items:
            raise BadRequestException("Order must have at least one item")
        
        total_price = 0.0
        
        # Validate and prepare order items
        order_items_data = []
        for item in order_create.items:
            # Get product - NotFoundException if not found
            product = ProductService.get_product_by_id(db, item.product_id)
            
            # Check stock availability
            if product.stock_quantity < item.quantity:
                raise UnprocessableEntityException(
                    f"Insufficient stock for '{product.name}'. Available: {product.stock_quantity}, Requested: {item.quantity}"
                )
            
            subtotal = product.price * item.quantity
            total_price += subtotal
            
            order_items_data.append({
                "product": product,
                "quantity": item.quantity,
                "unit_price": product.price,
                "subtotal": subtotal
            })
        
        # Create order
        db_order = Order(
            user_id=user_id,
            total_price=total_price,
            status="pending"
        )
        db.add(db_order)
        db.flush()  # Get the order ID without committing
        
        # Create order items and deduct stock
        for item_data in order_items_data:
            db_order_item = OrderItem(
                order_id=db_order.id,
                product_id=item_data["product"].id,
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
                subtotal=item_data["subtotal"]
            )
            db.add(db_order_item)
            
            # Deduct stock from product
            item_data["product"].stock_quantity -= item_data["quantity"]
        
        db.commit()
        db.refresh(db_order)
        return db_order
    
    @staticmethod
    def get_order_by_id(db: Session, order_id: int) -> Order:
        """
        Get order by ID.
        
        Args:
            db: Database session
            order_id: Order ID
            
        Returns:
            Order object
            
        Raises:
            NotFoundException: If order not found
        """
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise NotFoundException(f"Order with ID {order_id} not found")
        return order
    
    @staticmethod
    def get_user_orders(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[Order]:
        """
        Get all orders for a specific user.
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of orders to skip
            limit: Maximum number of orders to return
            
        Returns:
            List of Order objects
        """
        return db.query(Order).filter(Order.user_id == user_id).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_order_status(db: Session, order_id: int, order_update: OrderUpdate) -> Order:
        """
        Update order status.
        
        Args:
            db: Database session
            order_id: Order ID
            order_update: Order update schema
            
        Returns:
            Updated Order object
            
        Raises:
            NotFoundException: If order not found
            BadRequestException: If invalid status
        """
        valid_statuses = ["pending", "completed", "cancelled"]
        if order_update.status not in valid_statuses:
            raise BadRequestException(
                f"Invalid status '{order_update.status}'. Must be one of: {', '.join(valid_statuses)}"
            )
        
        order = OrderService.get_order_by_id(db, order_id)
        order.status = order_update.status
        
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def delete_order(db: Session, order_id: int) -> dict:
        """
        Delete an order.
        
        Args:
            db: Database session
            order_id: Order ID
            
        Returns:
            Success message
            
        Raises:
            NotFoundException: If order not found
        """
        order = OrderService.get_order_by_id(db, order_id)
        db.delete(order)
        db.commit()
        return {"message": f"Order with ID {order_id} deleted successfully"}
