from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Outgoing borrow record details
class BorrowRecordResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    issued_at: datetime
    due_date: datetime
    returned_at: Optional[datetime] = None
    status: str

    class Config:
        from_attributes = True

# Outgoing response when a book is returned
class ReturnResponse(BaseModel):
    borrow_record: BorrowRecordResponse
    overdue_days: int
    fine: float
