from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.sql import func

from app.database import Base


class VoiceInstruction(Base):
    __tablename__ = "voice_instructions"

    id = Column(String(50), primary_key=True)
    sender_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    recipient_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    file_path = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
