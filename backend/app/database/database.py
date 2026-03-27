from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# External DB Engine for Sync
external_engine = create_engine(settings.EXTERNAL_DB_URL, pool_pre_ping=True)
ExternalSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=external_engine)

def get_external_db():
    db = ExternalSessionLocal()
    try:
        yield db
    finally:
        db.close()
