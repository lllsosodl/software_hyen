# SQLite + SQLAlchemy 설정
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_PATH = os.environ.get("DB_PATH", "sqlite:///app.db")
ENGINE = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SESSION = sessionmaker(bind=ENGINE)
BASE = declarative_base()


def get_db():
    db = SESSION()
    try:
        yield db
    finally:
        db.close()
