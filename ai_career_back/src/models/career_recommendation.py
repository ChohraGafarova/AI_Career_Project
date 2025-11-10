from sqlalchemy import (
    Column,
    Integer,
    String,
    JSON,
    ForeignKey,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    career_options = Column(JSON, nullable=False)  # List of dicts with career and salary
    recommended_courses = Column(JSON, nullable=False)  # List of courses recommended
    roadmap = Column(JSON, nullable=False)  # List of roadmap steps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="career_recommendations")
