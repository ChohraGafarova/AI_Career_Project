from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    func,
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class MotivationQuote(Base):
    __tablename__ = "motivation_quotes"

    id = Column(Integer, primary_key=True, index=True)
    quote_text = Column(Text, nullable=False)
    author = Column(String(128), nullable=True)


class UserMotivationProgress(Base):
    __tablename__ = "user_motivation_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    streak_count = Column(Integer, default=0)
    last_active = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    achievements = Column(Text, nullable=True)
    reminders_enabled = Column(Boolean, default=True)
