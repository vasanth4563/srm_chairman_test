from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.domain.users.models import User

from .schemas import CategoryOut, CreateCategoryRequest, CreateSubcategoryRequest, SubcategoryOut
from .service import create_category, create_subcategory, delete_subcategory, get_all_categories

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return get_all_categories(db)


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category_endpoint(
    body: CreateCategoryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "owner"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin or owner only")
    cat = create_category(db, body)
    if cat is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists")
    return {**cat.__dict__, "subcategories": []}


@router.post("/{category_id}/subcategories", response_model=SubcategoryOut, status_code=status.HTTP_201_CREATED)
def create_subcategory_endpoint(
    category_id: str,
    body: CreateSubcategoryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "owner"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin or owner only")
    sub = create_subcategory(db, category_id, body)
    if sub is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return sub


@router.delete("/subcategories/{subcategory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subcategory_endpoint(
    subcategory_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "owner"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin or owner only")
    if not delete_subcategory(db, subcategory_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found")
