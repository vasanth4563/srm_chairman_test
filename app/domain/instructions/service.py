import logging
from pathlib import Path

from sqlalchemy.orm import Session, aliased

from app.domain.uploads.service import write_file
from app.domain.users.models import User

from .models import VoiceInstruction

logger = logging.getLogger(__name__)


async def save_voice_instruction(
    sender_id: str,
    recipient_id: str,
    file,
    db: Session,
) -> str:
    filename_prefix = f"instruction_{sender_id}_to_{recipient_id}"
    instruction_id, _, file_path = await write_file(file, filename_prefix)

    instruction = VoiceInstruction(
        id=instruction_id,
        sender_id=sender_id,
        recipient_id=recipient_id,
        file_path=str(file_path),
    )
    db.add(instruction)
    db.commit()
    return instruction_id


def get_voice_instructions(current_user: User, db: Session) -> list[dict]:
    Sender = aliased(User)
    Recipient = aliased(User)
    query = (
        db.query(VoiceInstruction, Sender, Recipient)
        .outerjoin(Sender, VoiceInstruction.sender_id == Sender.id)
        .outerjoin(Recipient, VoiceInstruction.recipient_id == Recipient.id)
    )

    if current_user.role == "employee":
        query = query.filter(VoiceInstruction.recipient_id == current_user.id)
    else:
        query = query.filter(VoiceInstruction.sender_id == current_user.id)

    return [
        {
            "id": instr.id,
            "sender": sender.name if sender else None,
            "recipient": recipient.name if recipient else None,
            "file_url": f"/uploads/voice_messages/{Path(instr.file_path).name}",
            "created_at": instr.created_at,
        }
        for instr, sender, recipient in query.all()
    ]
