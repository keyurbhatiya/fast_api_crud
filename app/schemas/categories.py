from pydantic import BaseModel, Field
from typing import List
from app.schemas.books import BookResponse

# Schema for incoming request to create a category
class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["Programming"])

# Schema for outgoing response
class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# Schema showing Category along with its list of books
class CategoryWithBooksResponse(CategoryResponse):
    books: List[BookResponse] = []
