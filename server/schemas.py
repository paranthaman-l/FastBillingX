# schemas.py
from pydantic import BaseModel
from typing import List, Optional

class ProductBase(BaseModel):
    id: str
    name: str
    price: float

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    class Config:
        orm_mode = True

class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int
    unit_price: float

class OrderCreate(BaseModel):
    items: List[OrderItemCreate]
    total_amount: float

class OrderItemOut(OrderItemCreate):
    id: int

class OrderOut(BaseModel):
    id: int
    total_amount: float
    items: List[OrderItemOut]
    class Config:
        orm_mode = True

class DetectionCreate(BaseModel):
    raw_label: str
    matched_product_id: Optional[str] = None
    matched_name: Optional[str] = None
