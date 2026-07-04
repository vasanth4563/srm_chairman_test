import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.domain.users.models import User

from .schemas import VoiceInstructionOut
from .service import get_voice_instructions, save_voice_instruction

router = APIRouter(prefix="/instructions", tags=["instructions"])
logger = logging.getLogger(__name__)

ELEVATED_ROLES = {"manager", "admin", "owner"}


@router.post("/voice")
async def upload_instruction(
    recipient_username: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    recipient = db.query(User).filter(User.username == recipient_username).first()
    if not recipient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipient not found")

    if current_user.role == "employee" and recipient.role == "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Employees may only send voice instructions to managers, admins, or owners",
        )

    try:
        instruction_id = await save_voice_instruction(current_user.id, recipient.id, file, db)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file type")
    except OverflowError:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File too large")
    except Exception:
        logger.exception("Error saving voice instruction")
        raise HTTPException(status_code=500, detail="Internal server error")

    return {"success": True, "message": "Instruction uploaded", "instruction_id": instruction_id}


@router.get("/voice", response_model=list[VoiceInstructionOut])
def list_instructions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_voice_instructions(current_user, db)
