# crud.py
from sqlalchemy.orm import Session
import models, schemas

def get_products(db: Session):
    return db.query(models.Product).all()

def get_product(db: Session, product_id: str):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def create_order(db: Session, order: schemas.OrderCreate):
    db_order = models.Order(total_amount=order.total_amount)
    db.add(db_order)
    db.flush()  # get id
    for item in order.items:
        db_item = models.OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price
        )
        db.add(db_item)
    db.commit()
    db.refresh(db_order)
    return db_order

def create_detection(db: Session, det: schemas.DetectionCreate):
    db_det = models.Detection(
        raw_label=det.raw_label,
        matched_product_id=det.matched_product_id,
        matched_name=det.matched_name
    )
    db.add(db_det)
    db.commit()
    db.refresh(db_det)
    return db_det
