from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from utils.validation import CareerRequestSchema
from core.database import get_db_session
from core.security import get_current_user
from core.ai_models import get_career_recommendations
from models.user import User
from models.career_recommendation import CareerRecommendation

from pydantic import BaseModel

router = APIRouter(prefix="/career", tags=["career"])


class CareerOption(BaseModel):
    career: str
    expected_salary: int


class CourseRecommendation(BaseModel):
    course_name: str
    estimated_time_hours: int


class CareerRecommendationResponse(BaseModel):
    career_options: List[CareerOption]
    recommended_courses: List[CourseRecommendation]
    roadmap: List[str]


@router.post("/recommend", response_model=CareerRecommendationResponse)
async def recommend_career(
    payload: CareerRequestSchema,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    query = await db.execute(select(User).filter(User.username == current_username))
    user = query.scalars().first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    user_profile = {
        "skills": payload.skills,
        "interests": payload.interests,
        "background": payload.background,
        "available_time": payload.available_time,
        "expected_salary": payload.expected_salary,
    }

    predictions = await get_career_recommendations([user_profile])
    recommendation = predictions[0]

    # Save recommendation to DB
    new_recommendation = CareerRecommendation(
        user_id=user.id,
        career_options=recommendation["career_options"],
        recommended_courses=recommendation["recommended_courses"],
        roadmap=recommendation["roadmap"],
    )
    db.add(new_recommendation)
    await db.commit()
    await db.refresh(new_recommendation)

    return CareerRecommendationResponse(
        career_options=[
            CareerOption(**opt) for opt in recommendation["career_options"]
        ],
        recommended_courses=[
            CourseRecommendation(**course) for course in recommendation["recommended_courses"]
        ],
        roadmap=recommendation["roadmap"],
    )
