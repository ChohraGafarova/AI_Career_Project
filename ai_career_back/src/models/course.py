from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String(256), nullable=False)
    description = Column(Text, nullable=True)
    estimated_time_hours = Column(Integer, nullable=False)
    related_career = Column(String(256), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Many-to-many with users for progress/bookmarks could be defined separately


class UserCourseProgress(Base):
    __tablename__ = "user_course_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    completed: bool = Column(Boolean, default=False)
    bookmarked: bool = Column(Boolean, default=False)
    progress_percent: int = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", backref="course_progress")
    course = relationship("Course", backref="user_progress")
