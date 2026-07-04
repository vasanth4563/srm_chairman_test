from pydantic import BaseModel


class SubcategoryOut(BaseModel):
    id: str
    name: str

    model_config = {"from_attributes": True}


class CategoryOut(BaseModel):
    id: str
    name: str
    label: str
    icon: str | None
    color: str | None
    bg_color: str | None
    subcategories: list[SubcategoryOut] = []

    model_config = {"from_attributes": True}


class CreateCategoryRequest(BaseModel):
    name: str
    label: str
    icon: str | None = None
    color: str = "#37474F"
    bg_color: str = "#ECEFF1"


class CreateSubcategoryRequest(BaseModel):
    name: str
