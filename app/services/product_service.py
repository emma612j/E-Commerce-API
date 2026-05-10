"""Product service layer - Business logic for product operations."""
from sqlalchemy.orm import Session
from app.models import Product
from app.schemas import ProductCreate, ProductUpdate
from app.core import BadRequestException, NotFoundException


class ProductService:
    """Service for product-related business logic."""
    
    @staticmethod
    def create_product(db: Session, product_create: ProductCreate) -> Product:
        """
        Create a new product.
        
        Args:
            db: Database session
            product_create: Product creation schema
            
        Returns:
            Created Product object
        """
        db_product = Product(
            name=product_create.name,
            description=product_create.description,
            price=product_create.price,
            stock_quantity=product_create.stock_quantity
        )
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    
    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Product:
        """
        Get product by ID.
        
        Args:
            db: Database session
            product_id: Product ID
            
        Returns:
            Product object
            
        Raises:
            NotFoundException: If product not found
        """
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise NotFoundException(f"Product with ID {product_id} not found")
        return product
    
    @staticmethod
    def get_all_products(db: Session, skip: int = 0, limit: int = 100) -> list[Product]:
        """
        Get all products with pagination.
        
        Args:
            db: Database session
            skip: Number of products to skip
            limit: Maximum number of products to return
            
        Returns:
            List of Product objects
        """
        return db.query(Product).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_product(db: Session, product_id: int, product_update: ProductUpdate) -> Product:
        """
        Update a product.
        
        Args:
            db: Database session
            product_id: Product ID
            product_update: Product update schema
            
        Returns:
            Updated Product object
            
        Raises:
            NotFoundException: If product not found
        """
        product = ProductService.get_product_by_id(db, product_id)
        
        # Update fields if provided
        if product_update.name is not None:
            product.name = product_update.name
        if product_update.description is not None:
            product.description = product_update.description
        if product_update.price is not None:
            product.price = product_update.price
        if product_update.stock_quantity is not None:
            product.stock_quantity = product_update.stock_quantity
        
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def delete_product(db: Session, product_id: int) -> dict:
        """
        Delete a product.
        
        Args:
            db: Database session
            product_id: Product ID
            
        Returns:
            Success message
            
        Raises:
            NotFoundException: If product not found
        """
        product = ProductService.get_product_by_id(db, product_id)
        db.delete(product)
        db.commit()
        return {"message": f"Product with ID {product_id} deleted successfully"}
