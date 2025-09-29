# main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, crud
from database import SessionLocal, engine, Base
from typing import List
from fastapi.middleware.cors import CORSMiddleware

# create tables if not exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Backend")

# Allow CORS for your frontend origin (adjust in prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5182"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/products", response_model=List[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)):
    return crud.get_products(db)

@app.post("/checkout", response_model=schemas.OrderOut)
def checkout(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    # optional: validate product ids exist & calculate total server-side
    total_calc = 0
    for it in order.items:
        prod = crud.get_product(db, it.product_id)
        if not prod:
            raise HTTPException(status_code=400, detail=f"Product {it.product_id} not found")
        total_calc += float(prod.price) * it.quantity
    # you can choose to trust client total or use total_calc
    if round(total_calc,2) != round(order.total_amount,2):
        raise HTTPException(status_code=400, detail=f"Total mismatch (server {total_calc} != client {order.total_amount})")
    db_order = crud.create_order(db, order)
    return db_order

@app.post("/detection")
def log_detection(d: schemas.DetectionCreate, db: Session = Depends(get_db)):
    det = crud.create_detection(db, d)
    return {"id": det.id, "status": "logged"}
