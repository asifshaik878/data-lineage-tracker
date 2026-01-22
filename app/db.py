from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file will be created automatically in project root
DATABASE_URL = "sqlite:///./lineage.db"

# connect_args needed only for SQLite
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create a session (used for DB queries and inserts)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for creating models (tables)
Base = declarative_base()
