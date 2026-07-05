from pydantic import BaseModel
from typing import List

class BookBorrowStat(BaseModel):
    book_id: int
    title: str
    borrow_count: int

    class Config:
        from_attributes = True

class AdminStatsResponse(BaseModel):
    total_books: int
    total_members: int
    active_borrowings: int
    overdue_borrowings: int
