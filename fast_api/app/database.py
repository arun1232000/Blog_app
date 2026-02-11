from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Format: postgresql://user:password@host/database
# Since you have no password, leave that part empty:
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:12345@localhost/fastapi"

# Create the engine
# (Note: 'check_same_thread' is only needed for SQLite)
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Create a session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our modelsd
Base = declarative_base()