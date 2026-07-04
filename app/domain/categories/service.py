import uuid

from sqlalchemy.orm import Session

from .models import Category, Subcategory
from .schemas import CreateCategoryRequest, CreateSubcategoryRequest


def get_all_categories(db: Session) -> list[dict]:
    cats = db.query(Category).all()
    result = []
    for cat in cats:
        subs = db.query(Subcategory).filter(Subcategory.category_id == cat.id).all()
        result.append({
            "id": cat.id,
            "name": cat.name,
            "label": cat.label,
            "icon": cat.icon,
            "color": cat.color,
            "bg_color": cat.bg_color,
            "subcategories": [{"id": s.id, "name": s.name} for s in subs],
        })
    return result


def create_category(db: Session, data: CreateCategoryRequest) -> Category | None:
    slug = data.name.strip().lower().replace(" ", "_")
    if db.query(Category).filter(Category.name == slug).first():
        return None
    cat = Category(
        id=str(uuid.uuid4()),
        name=slug,
        label=data.label,
        icon=data.icon,
        color=data.color,
        bg_color=data.bg_color,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def delete_subcategory(db: Session, subcategory_id: str) -> bool:
    sub = db.query(Subcategory).filter(Subcategory.id == subcategory_id).first()
    if not sub:
        return False
    db.delete(sub)
    db.commit()
    return True


def create_subcategory(db: Session, category_id: str, data: CreateSubcategoryRequest) -> Subcategory | None:
    if not db.query(Category).filter(Category.id == category_id).first():
        return None
    sub = Subcategory(
        id=str(uuid.uuid4()),
        category_id=category_id,
        name=data.name.strip(),
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub
