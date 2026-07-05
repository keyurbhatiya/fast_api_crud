from pydantic import BaseModel, Field
from typing import Optional

# Schema for incoming request to create a book
class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["The Hobbit"])
    author: str = Field(..., min_length=1, max_length=100, examples=["J.R.R. Tolkien"])
    # We remove min_length=10 and max_length=13 to allow any length
    isbn: str = Field(..., min_length=1, examples=["9780261102217"])
    pages: Optional[int] = Field(default=None, gt=0)
    total_copies: int = Field(default=1, ge=0, examples=[5])
    category_id: Optional[int] = Field(default=None, examples=[1])

# Schema for incoming request to update a book
class BookUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    author: Optional[str] = Field(default=None, min_length=1, max_length=100)
    isbn: Optional[str] = Field(default=None, min_length=1)
    pages: Optional[int] = Field(default=None, gt=0)
    total_copies: Optional[int] = Field(default=None, ge=0)
    category_id: Optional[int] = Field(default=None)

# Schema for outgoing response
class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    pages: Optional[int] = None
    total_copies: int
    available_copies: int
    category_id: Optional[int] = None

    class Config:
        from_attributes = True
