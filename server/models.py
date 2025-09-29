# models.py
from sqlalchemy import Column, String, Integer, Numeric, BigInteger, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    price = Column(Numeric(10,2), nullable=False)

class Order(Base):
    __tablename__ = "orders"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    total_amount = Column(Numeric(10,2), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(BigInteger, ForeignKey("orders.id"), nullable=False)
    product_id = Column(String(50), ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10,2), nullable=False)

    order = relationship("Order", back_populates="items")
    # product relationship optional:
    # product = relationship("Product")

class Detection(Base):
    __tablename__ = "detections"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    raw_label = Column(String(500), nullable=False)
    matched_product_id = Column(String(50), ForeignKey("products.id"), nullable=True)
    matched_name = Column(String(200), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
