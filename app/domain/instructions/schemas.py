from datetime import datetime

from pydantic import BaseModel


class VoiceInstructionOut(BaseModel):
    id: str
    sender: str | None
    recipient: str | None
    file_url: str
    created_at: datetime
