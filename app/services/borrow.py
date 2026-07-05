from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timedelta, timezone
from app import models

# Business Logic to Borrow a Book
def borrow_book(db: Session, user_id: int, book_id: int) -> models.BorrowRecord:
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID {book_id} not found"
        )
        
    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book is currently not available for borrowing. All copies are checked out."
        )

    duplicate_borrow = db.query(models.BorrowRecord).filter(
        models.BorrowRecord.user_id == user_id,
        models.BorrowRecord.book_id == book_id,
        models.BorrowRecord.status == "borrowed"
    ).first()
    if duplicate_borrow:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already borrowed an active copy of this book."
        )

    active_borrows_count = db.query(models.BorrowRecord).filter(
        models.BorrowRecord.user_id == user_id,
        models.BorrowRecord.status == "borrowed"
    ).count()
    if active_borrows_count >= 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot borrow more than 5 books active at the same time."
        )

    book.available_copies -= 1
    
    issued_date = datetime.now(timezone.utc)
    due_date = issued_date + timedelta(days=14)
    
    borrow_record = models.BorrowRecord(
        user_id=user_id,
        book_id=book_id,
        issued_at=issued_date,
        due_date=due_date,
        status="borrowed"
    )
    
    db.add(borrow_record)
    db.commit()
    db.refresh(borrow_record)
    return borrow_record

# Business Logic to Return a Book & Calculate Fines
def return_book(db: Session, borrow_id: int) -> dict:
    # 1. Fetch borrow record and check if it exists
    record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == borrow_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Borrow record with ID {borrow_id} not found"
        )
        
    # 2. Check if already returned
    if record.status == "returned":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This book has already been returned."
        )

    # 3. Mark return timestamp
    return_date = datetime.now(timezone.utc)
    record.returned_at = return_date
    record.status = "returned"

    # 4. Increment available copies of the book
    book = db.query(models.Book).filter(models.Book.id == record.book_id).first()
    if book:
        book.available_copies += 1

    # 5. Calculate fine (₹10 / $10 per day late fine)
    overdue_days = 0
    fine = 0.0
    
    if return_date > record.due_date:
        delta = return_date - record.due_date
        overdue_days = delta.days
        # If there is a fractional day late (e.g. 2 hours), count it as 1 full day
        if delta.total_seconds() > 0 and overdue_days == 0:
            overdue_days = 1
        fine = overdue_days * 10.0

    db.commit()
    db.refresh(record)

    return {
        "borrow_record": record,
        "overdue_days": overdue_days,
        "fine": fine
    }
