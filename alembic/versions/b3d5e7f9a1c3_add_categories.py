"""add categories and subcategories

Revision ID: b3d5e7f9a1c3
Revises: 51633bc0052f
Create Date: 2026-07-04 12:00:00.000000

"""
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b3d5e7f9a1c3'
down_revision: Union[str, None] = '51633bc0052f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


CATEGORIES = [
    {"id": "cat_birds",       "name": "birds",       "label": "Poultry",          "icon": "Bird",   "color": "#D84315", "bg_color": "#FBE9E7"},
    {"id": "cat_fish",        "name": "fish",        "label": "Aquaculture",       "icon": "Fish",   "color": "#0277BD", "bg_color": "#E1F5FE"},
    {"id": "cat_pond",        "name": "pond",        "label": "Pond Operations",   "icon": "Waves",  "color": "#0097A7", "bg_color": "#E0F7FA"},
    {"id": "cat_health",      "name": "health",      "label": "Daily Health",      "icon": "Heart",  "color": "#00ACC1", "bg_color": "#E0F7FA"},
    {"id": "cat_calves",      "name": "calves",      "label": "Calves Pen",        "icon": "Baby",   "color": "#6A1B9A", "bg_color": "#F3E5F5"},
    {"id": "cat_cow_shed",    "name": "cow_shed",    "label": "Dairy Shed",        "icon": "Home",   "color": "#00695C", "bg_color": "#E0F2F1"},
    {"id": "cat_vehicles",    "name": "vehicles",    "label": "Vehicles",          "icon": "Truck",  "color": "#37474F", "bg_color": "#ECEFF1"},
    {"id": "cat_maintenance", "name": "maintenance", "label": "Maintenance",       "icon": "Wrench", "color": "#4E342E", "bg_color": "#EFEBE9"},
]

SUBCATEGORIES = {
    "cat_birds":       ["Feed", "Water & Hydration", "Egg Collection", "Vaccination"],
    "cat_fish":        ["Oxygen Levels", "pH Check", "Feeding", "Tank Cleaning"],
    "cat_pond":        ["Water Level", "Algae Clearance", "Filters", "Water Quality"],
    "cat_health":      ["Diet", "Therapy", "Vitals", "Activity Check"],
    "cat_calves":      ["Milk Feeding", "Vaccines", "Weight Tracker", "Hygiene"],
    "cat_cow_shed":    ["Milking", "Feed Check", "Sanitation", "Health Logs"],
    "cat_vehicles":    ["Tractors", "Trucks", "Fuel Check", "Driver Logs"],
    "cat_maintenance": ["Generators", "Pumps", "Daily Repairs", "Equipment Check"],
}


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("id", sa.String(50), nullable=False),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("icon", sa.String(50), nullable=True),
        sa.Column("color", sa.String(20), nullable=True),
        sa.Column("bg_color", sa.String(20), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "subcategories",
        sa.Column("id", sa.String(50), nullable=False),
        sa.Column("category_id", sa.String(50), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    for cat in CATEGORIES:
        op.execute(
            sa.text(
                "INSERT INTO categories (id, name, label, icon, color, bg_color) "
                "VALUES (:id, :name, :label, :icon, :color, :bg_color)"
            ).bindparams(**cat)
        )

    for cat_id, subs in SUBCATEGORIES.items():
        for sub_name in subs:
            op.execute(
                sa.text(
                    "INSERT INTO subcategories (id, category_id, name) "
                    "VALUES (:id, :category_id, :name)"
                ).bindparams(id=str(uuid.uuid4()), category_id=cat_id, name=sub_name)
            )


def downgrade() -> None:
    op.drop_table("subcategories")
    op.drop_table("categories")
