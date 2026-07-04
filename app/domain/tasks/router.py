import logging
from datetime import date

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.domain.users.models import User

from .models import Task
from .schemas import CreateTaskRequest, DayStatsOut, TaskOut, ToggleRequest, VoiceMessageOut
from .service import create_task, get_tasks, get_voice_messages, get_weekly_stats, save_voice_message

router = APIRouter(prefix="/tasks", tags=["tasks"])
logger = logging.getLogger(__name__)

ELEVATED_ROLES = {"manager", "admin", "owner"}


@router.get("", response_model=list[TaskOut])
def list_tasks(
    username: str | None = None,
    date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_tasks(db, username, current_user, filter_date=date)


@router.get("/weekly", response_model=list[DayStatsOut])
def weekly_stats(
    date: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    from datetime import date as date_type
    ref = date_type.fromisoformat(date) if date else date_type.today()
    return get_weekly_stats(db, ref)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_task_endpoint(
    body: CreateTaskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "owner"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin or owner only")
    return create_task(db, body)


@router.post("/{task_id}/toggle")
def toggle(
    task_id: str,
    request: ToggleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if current_user.role == "employee" and task.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to toggle this task",
        )

    task.status = request.status
    db.commit()
    return {"success": True, "message": f"Task toggled to {request.status}"}


@router.post("/{task_id}/voice")
async def upload_voice(
    task_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        voice_id = await save_voice_message(task_id, current_user, file, db)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file type")
    except OverflowError:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File too large")
    except Exception:
        logger.exception("Error saving voice message")
        raise HTTPException(status_code=500, detail="Internal server error")
    return {"success": True, "message": "Voice message uploaded", "voice_id": voice_id}


@router.get("/{task_id}/voice", response_model=list[VoiceMessageOut])
def list_voice(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if current_user.role == "employee" and task.assigned_to != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    return get_voice_messages(task_id, db)
