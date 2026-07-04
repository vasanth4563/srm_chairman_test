import logging
import uuid
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

from app.domain.uploads.service import write_file
from app.domain.users.models import User

from .models import Task, VoiceMessage
from .schemas import CreateTaskRequest

logger = logging.getLogger(__name__)
UPLOAD_DIR = Path("uploads/voice_messages")


def _matches_date(task_due_date: date | None, repeat: str, requested_date: date) -> bool:
    """Return True if this task should appear on requested_date given its repeat rule."""
    if task_due_date is None:
        return True  # no due date = always visible
    if repeat == "daily":
        return task_due_date <= requested_date
    if repeat == "weekly":
        return task_due_date.weekday() == requested_date.weekday()
    if repeat == "weekdays":
        return requested_date.weekday() < 5  # Mon=0 … Fri=4
    if repeat == "weekends":
        return requested_date.weekday() >= 5  # Sat=5, Sun=6
    # "none" — one-time task, exact date match
    return task_due_date == requested_date


def _task_to_dict(task: Task, user: User | None) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "category": task.category,
        "subcategory": task.subcategory,
        "status": task.status,
        "assignedTo": user.name if user else None,
        "priority": task.priority,
        "dueDate": task.due_date,
        "repeat": task.repeat,
    }


def get_tasks(
    db: Session,
    username: str | None,
    current_user: User,
    filter_date: date | None = None,
) -> list[dict]:
    query = db.query(Task, User).outerjoin(User, Task.assigned_to == User.id)

    if username:
        target = db.query(User).filter(User.username == username).first()
        if not target:
            return []
        if current_user.role == "employee" and target.id != current_user.id:
            return []
        query = query.filter(Task.assigned_to == target.id)
    elif current_user.role == "employee":
        query = query.filter(Task.assigned_to == current_user.id)

    results = []
    for task, user in query.all():
        if filter_date is not None and not _matches_date(task.due_date, task.repeat, filter_date):
            continue
        results.append(_task_to_dict(task, user))
    return results


def get_weekly_stats(db: Session, ref_date: date) -> list[dict]:
    monday = ref_date - timedelta(days=ref_date.weekday())
    tasks = db.query(Task).all()
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    result = []
    for i, day_name in enumerate(day_names):
        day = monday + timedelta(days=i)
        day_tasks = [t for t in tasks if _matches_date(t.due_date, t.repeat, day)]
        total = len(day_tasks)
        completed = sum(1 for t in day_tasks if t.status == "completed")
        rate = round((completed / total) * 100) if total > 0 else 0
        result.append({"day": day_name, "date": day, "total": total, "completed": completed, "rate": rate})
    return result


async def save_voice_message(
    task_id: str,
    current_user: User,
    file,
    db: Session,
) -> str:
    filename_prefix = f"task_{task_id}_{current_user.id}"
    file_id, _, file_path = await write_file(file, filename_prefix)

    msg = VoiceMessage(
        id=file_id,
        task_id=task_id,
        user_id=current_user.id,
        file_path=str(file_path),
    )
    db.add(msg)
    db.commit()
    return file_id


def create_task(db: Session, data: CreateTaskRequest) -> dict:
    assigned_user = None
    if data.assigned_to_username:
        assigned_user = (
            db.query(User).filter(User.username == data.assigned_to_username.strip().lower()).first()
        )

    task = Task(
        id=str(uuid.uuid4()),
        title=data.title,
        category=data.category,
        subcategory=data.subcategory or "Daily Routine",
        status="pending",
        assigned_to=assigned_user.id if assigned_user else None,
        priority=data.priority,
        due_date=data.due_date or date.today(),
        repeat=data.repeat,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return _task_to_dict(task, assigned_user)


def get_voice_messages(task_id: str, db: Session) -> list[dict]:
    rows = (
        db.query(VoiceMessage, User)
        .outerjoin(User, VoiceMessage.user_id == User.id)
        .filter(VoiceMessage.task_id == task_id)
        .all()
    )
    return [
        {
            "id": msg.id,
            "user": user.name if user else None,
            "file_url": f"/uploads/voice_messages/{Path(msg.file_path).name}",
            "created_at": msg.created_at,
        }
        for msg, user in rows
    ]
