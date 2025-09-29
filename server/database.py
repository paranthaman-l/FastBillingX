# database.py
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "testdata")

# URL-encode user & password to handle special chars (like @, :, / ...)
DB_USER_ENC = quote_plus(DB_USER)
DB_PASS_ENC = quote_plus(DB_PASS)

# If you set DATABASE_URL in env, prefer it; otherwise build safely encoded URL
DATABASE_URL = os.getenv("DATABASE_URL") or f"mysql+pymysql://{DB_USER_ENC}:{DB_PASS_ENC}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

# For debug you can uncomment echo=True
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True,
    # echo=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Optional small helper to get a session
def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
