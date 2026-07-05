from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional

from app import models, dependencies
from app.schemas.books import BookCreate, BookUpdate, BookResponse

router = APIRouter(
    prefix="/books",
    tags=["Books"]
)

# GET /books - Supports search, category filter, availability check, and pagination
@router.get("/", response_model=List[BookResponse])
def get_books(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    available_only: bool = False,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(dependencies.get_db)
):
    # Start building a dynamic query
    query = db.query(models.Book)
    
    # 1. Search filter: search in title, author, or isbn case-insensitively
    if search:
        query = query.filter(
            or_(
                models.Book.title.ilike(f"%{search}%"),
                models.Book.author.ilike(f"%{search}%"),
                models.Book.isbn.ilike(f"%{search}%")
            )
        )
        
    # 2. Category filter: only show books in a specific category
    if category_id:
        query = query.filter(models.Book.category_id == category_id)
        
    # 3. Availability filter: only show books where available_copies > 0
    if available_only:
        query = query.filter(models.Book.available_copies > 0)
        
    # 4. Apply pagination offsets and fetch results
    books = query.offset(skip).limit(limit).all()
    return books

# GET /books/{book_id}
@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(dependencies.get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Book with ID {book_id} not found"
        )
    return book

# GET /books/isbn/{isbn}
@router.get("/isbn/{isbn}", response_model=BookResponse)
def get_book_by_isbn(isbn: str, db: Session = Depends(dependencies.get_db)):
    book = db.query(models.Book).filter(models.Book.isbn == isbn).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Book with ISBN {isbn} not found"
        )
    return book

# POST /books
@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    book_data: BookCreate, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    existing_book = db.query(models.Book).filter(models.Book.isbn == book_data.isbn).first()
    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Book with ISBN {book_data.isbn} already exists."
        )
    
    if book_data.category_id:
        category = db.query(models.Category).filter(models.Category.id == book_data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {book_data.category_id} does not exist."
            )
            
    new_book = models.Book(
        title=book_data.title,
        author=book_data.author,
        isbn=book_data.isbn,
        pages=book_data.pages,
        total_copies=book_data.total_copies,
        available_copies=book_data.total_copies,
        category_id=book_data.category_id
    )
    
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

# PATCH /books/{book_id}
@router.patch("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int, 
    book_data: BookUpdate, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Book with ID {book_id} not found"
        )
        
    update_data = book_data.model_dump(exclude_unset=True)
    
    if "isbn" in update_data:
        existing_book = db.query(models.Book).filter(
            models.Book.isbn == update_data["isbn"], 
            models.Book.id != book_id
        ).first()
        if existing_book:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="ISBN already in use by another book."
            )
            
    if "category_id" in update_data and update_data["category_id"] is not None:
        category = db.query(models.Category).filter(models.Category.id == update_data["category_id"]).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {update_data['category_id']} does not exist."
            )
            
    if "total_copies" in update_data:
        diff = update_data["total_copies"] - book.total_copies
        if book.available_copies + diff < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot reduce total copies. Some copies are currently borrowed."
            )
        book.available_copies += diff

    for key, value in update_data.items():
        if key != "available_copies":
            setattr(book, key, value)
        
    db.commit()
    db.refresh(book)
    return book

# DELETE /books/{book_id}
@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin"]))
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Book with ID {book_id} not found"
        )
        
    db.delete(book)
    db.commit()
    return
