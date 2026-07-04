from sqlalchemy import Column, Date, DateTime, ForeignKey, String
from sqlalchemy.sql import func

from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(50), primary_key=True)
    title = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    subcategory = Column(String(50), default="Daily Routine")
    status = Column(String(20), default="pending")
    assigned_to = Column(String(50), ForeignKey("users.id"))
    priority = Column(String(20), default="medium")
    due_date = Column(Date, nullable=True)
    repeat = Column(String(20), nullable=False, default="none")


class VoiceMessage(Base):
    __tablename__ = "voice_messages"

    id = Column(String(50), primary_key=True)
    task_id = Column(String(50), ForeignKey("tasks.id"), nullable=False)
    user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    file_path = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
