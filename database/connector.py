from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from .schemas import DatabaseConfig

config = DatabaseConfig()

engine = create_engine(
    config.url,
    pool_size=config.pool_size,
    max_overflow=config.max_overflow,
    pool_pre_ping=True)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()

def get_db():
    '''Dependency to get the local session for the database.'''
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

