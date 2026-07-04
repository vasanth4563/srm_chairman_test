import secrets
import sys

from app.database import SessionLocal
from app.domain.auth.service import get_password_hash
from app.domain.tasks.models import Task
from app.domain.users.models import User

USERS = [
    {"id": "u1", "username": "john_doe",      "name": "John Doe",      "role": "owner"},
    {"id": "u2", "username": "jane_smith",     "name": "Jane Smith",    "role": "admin"},
    {"id": "u3", "username": "bob_jones",      "name": "Bob Jones",     "role": "manager"},
    {"id": "u4", "username": "alice_brown",    "name": "Alice Brown",   "role": "employee"},
    {"id": "u5", "username": "charlie_davis",  "name": "Charlie Davis", "role": "employee"},
]

TASKS = [
    {"id": "t1", "title": "Feed livestock",   "category": "Livestock",    "assigned_to": "u4"},
    {"id": "t2", "title": "Water crops",       "category": "Crops",        "assigned_to": "u5"},
    {"id": "t3", "title": "Check irrigation",  "category": "Crops",        "assigned_to": "u4"},
    {"id": "t4", "title": "Repair fence",      "category": "Maintenance",  "assigned_to": "u5"},
    {"id": "t5", "title": "Inventory check",   "category": "Admin",        "assigned_to": "u3"},
]


def seed() -> None:
    db = SessionLocal()
    try:
        if db.query(User).first():
            print("Database already seeded — skipping.")
            return

        employee_pw = secrets.token_urlsafe(12)
        manager_pw  = secrets.token_urlsafe(12)
        owner_pw    = secrets.token_urlsafe(12)

        role_passwords = {
            "employee": employee_pw,
            "manager":  manager_pw,
            "admin":    manager_pw,
            "owner":    owner_pw,
        }

        for u in USERS:
            db.add(User(
                id=u["id"],
                username=u["username"],
                name=u["name"],
                role=u["role"],
                password=get_password_hash(role_passwords[u["role"]]),
            ))

        db.flush()

        for t in TASKS:
            db.add(Task(
                id=t["id"],
                title=t["title"],
                category=t["category"],
                assigned_to=t["assigned_to"],
            ))

        db.commit()

        print("Seeding complete. Generated passwords (record these now):")
        print(f"  employees : {employee_pw}")
        print(f"  managers  : {manager_pw}")
        print(f"  owners    : {owner_pw}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
