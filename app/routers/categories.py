from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app import models, dependencies
from app.schemas.categories import CategoryCreate, CategoryResponse, CategoryWithBooksResponse

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

# POST /categories - Secured for Admin & Librarian
@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    existing = db.query(models.Category).filter(models.Category.name == category_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category_data.name}' already exists."
        )
    
    new_category = models.Category(name=category_data.name)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

# GET /categories - Public
@router.get("/", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(dependencies.get_db)):
    return db.query(models.Category).all()

# GET /categories/{category_id} - Public
@router.get("/{category_id}", response_model=CategoryWithBooksResponse)
def get_category(category_id: int, db: Session = Depends(dependencies.get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    return category

# PATCH /categories/{category_id} - Secured for Admin & Librarian
@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int, 
    category_data: CategoryCreate, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin", "librarian"]))
):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
        
    existing = db.query(models.Category).filter(
        models.Category.name == category_data.name, 
        models.Category.id != category_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category_data.name}' already exists."
        )
        
    category.name = category_data.name
    db.commit()
    db.refresh(category)
    return category

# DELETE /categories/{category_id} - Secured for Admin only
@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int, 
    db: Session = Depends(dependencies.get_db),
    current_user: models.User = Depends(dependencies.RoleChecker(["admin"]))
):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    db.delete(category)
    db.commit()
    return
