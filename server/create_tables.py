# create_tables.py
from dotenv import load_dotenv
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
import os

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "testdata")

DB_USER_ENC = quote_plus(DB_USER)
DB_PASS_ENC = quote_plus(DB_PASS)

# 1) connect to MySQL server WITHOUT specifying DB, then ensure DB exists
engine_no_db = create_engine(
    f"mysql+pymysql://{DB_USER_ENC}:{DB_PASS_ENC}@{DB_HOST}:{DB_PORT}/?charset=utf8mb4",
    pool_pre_ping=True,
    future=True,
)

print(f"Ensuring database `{DB_NAME}` exists on {DB_HOST}:{DB_PORT} ...")
with engine_no_db.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    conn.commit()
print("Database ensured.")

# 2) Now import the app's database engine and models and create tables
# (import after DB exists to avoid engine connect errors at import-time)
from database import engine, Base
import models
from sqlalchemy.orm import sessionmaker

Base.metadata.create_all(bind=engine)
print("Tables created (if not existed).")

# 3) Optional: seed default products
SessionLocal = sessionmaker(bind=engine)
session = SessionLocal()

products = [
    {"id": "banana", "name": "Banana", "price": 10.00},
    {"id": "orange", "name": "Orange", "price": 20.00},
    {"id": "apple", "name": "Apple", "price": 25.00},
    {"id": "bottle", "name": "Water Bottle", "price": 15.00},
    {"id": "mobile", "name": "Smart Phone", "price": 21000.00},
    {"id": "remote", "name": "Remote", "price": 100.00},
]

from models import Product

for p in products:
    exists = session.query(Product).filter(Product.id == p["id"]).first()
    if not exists:
        session.add(Product(**p))

session.commit()
session.close()
print("Seeded products (if not existed).")
