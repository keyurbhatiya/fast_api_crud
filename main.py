# This file has been refactored and modularized into the 'app' directory!
#
# Please use:
#   app/main.py - Main entry point
#   app/database.py - SQLAlchemy database connection setup
#   app/models.py - SQLAlchemy models
#   app/schemas/ - Pydantic validation schemas
#   app/routers/ - APIRouter endpoints
#
# To run the application, use:
#   uvicorn app.main:app --reload

from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def read_root():
    return {
        "message": "The application has been refactored! Please run: uvicorn app.main:app --reload"
    }
