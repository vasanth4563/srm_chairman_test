from sqlalchemy import Column, ForeignKey, String

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(String(50), primary_key=True)
    name = Column(String(50), unique=True, nullable=False)  # slug, matches task.category
    label = Column(String(100), nullable=False)
    icon = Column(String(50))   # lucide icon name, e.g. "Bird"
    color = Column(String(20))
    bg_color = Column(String(20))


class Subcategory(Base):
    __tablename__ = "subcategories"

    id = Column(String(50), primary_key=True)
    category_id = Column(String(50), ForeignKey("categories.id"), nullable=False)
    name = Column(String(100), nullable=False)
