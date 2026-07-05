from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone
from typing import List

from app import models, dependencies
from app.schemas.admin import AdminStatsResponse, BookBorrowStat
from app.schemas.users import UserResponse
from app.schemas.borrow import BorrowRecordResponse

router = APIRouter(
    prefix="/admin",
    tags=["Admin Reports"]
)

# 1. GET /admin/users - List all users (Admin only)
@router.get("/users", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin"]))
):
    return db.query(models.User).all()

# 2. GET /admin/borrowings - List all borrow records (Admin/Librarian only)
@router.get("/borrowings", response_model=List[BorrowRecordResponse])
def list_borrowings(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    return db.query(models.BorrowRecord).offset(skip).limit(limit).all()

# 3. GET /admin/overdue - List all active overdue borrowings (Admin/Librarian only)
@router.get("/overdue", response_model=List[BorrowRecordResponse])
def list_overdue_borrowings(
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    now_utc = datetime.now(timezone.utc)
    overdue = db.query(models.BorrowRecord).filter(
        models.BorrowRecord.status == "borrowed",
        models.BorrowRecord.due_date < now_utc
    ).all()
    return overdue

# 4. GET /admin/statistics - Aggregate Summary Statistics (Admin only)
@router.get("/statistics", response_model=AdminStatsResponse)
def get_library_statistics(
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin"]))
):
    now_utc = datetime.now(timezone.utc)
    
    # Sum total book copies across all book listings
    total_books = db.query(func.sum(models.Book.total_copies)).scalar() or 0
    
    # Count users with role 'member'
    total_members = db.query(models.User).filter(models.User.role == "member").count()
    
    # Count active borrowings
    active_borrowings = db.query(models.BorrowRecord).filter(models.BorrowRecord.status == "borrowed").count()
    
    # Count overdue borrowings
    overdue_borrowings = db.query(models.BorrowRecord).filter(
        models.BorrowRecord.status == "borrowed",
        models.BorrowRecord.due_date < now_utc
    ).count()
    
    return {
        "total_books": total_books,
        "total_members": total_members,
        "active_borrowings": active_borrowings,
        "overdue_borrowings": overdue_borrowings
    }

# 5. GET /admin/most-borrowed-books - Aggregate popular books query (Admin/Librarian only)
@router.get("/most-borrowed-books", response_model=List[BookBorrowStat])
def get_most_borrowed_books(
    limit: int = 5,
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    # Perform grouping query joining Book with BorrowRecord
    stats = db.query(
        models.Book.id.label("book_id"),
        models.Book.title.label("title"),
        func.count(models.BorrowRecord.id).label("borrow_count")
    ).join(
        models.BorrowRecord, models.Book.id == models.BorrowRecord.book_id
    ).group_by(
        models.Book.id
    ).order_by(
        func.count(models.BorrowRecord.id).desc()
    ).limit(limit).all()
    
    return stats
