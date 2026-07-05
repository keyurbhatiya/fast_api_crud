from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app import models, dependencies
from app.services import borrow as borrow_service
from app.schemas.borrow import BorrowRecordResponse, ReturnResponse

router = APIRouter(
    prefix="/borrow",
    tags=["Borrowing System"]
)

# POST /borrow/{book_id} - Borrow a book
@router.post("/{book_id}", response_model=BorrowRecordResponse, status_code=status.HTTP_201_CREATED)
def borrow_book(
    book_id: int,
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.get_current_user)
):
    return borrow_service.borrow_book(db, user_id=current_user.id, book_id=book_id)

# POST /borrow/{borrow_id}/return - Return a book
@router.post("/{borrow_id}/return", response_model=ReturnResponse)
def return_book(
    borrow_id: int,
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.get_current_user)
):
    return borrow_service.return_book(db, borrow_id=borrow_id)

# GET /borrow/my-active - Get active borrowings for current user
@router.get("/my-active", response_model=List[BorrowRecordResponse])
def get_my_active_borrowings(
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.get_current_user)
):
    return db.query(models.BorrowRecord).filter(
        models.BorrowRecord.user_id == current_user.id,
        models.BorrowRecord.status == "borrowed"
    ).all()

# GET /borrow/my-history - Get full borrowing history for current user
@router.get("/my-history", response_model=List[BorrowRecordResponse])
def get_my_borrowing_history(
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.get_current_user)
):
    return db.query(models.BorrowRecord).filter(
        models.BorrowRecord.user_id == current_user.id
    ).all()
