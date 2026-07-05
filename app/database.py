import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set in the environment variables.")

# 1. Create the engine to connect to PostgreSQL
# (Note: postgresql:// is synchronous, which works perfectly with psycopg2-binary)
engine = create_engine(DATABASE_URL)

# 2. Create a SessionLocal class. Each instance of this class will be a database session.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Create the declarative Base class.
# Our SQLAlchemy models will inherit from this class to define tables.
Base = declarative_base()
