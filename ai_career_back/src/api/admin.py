from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.database import get_db_session
from core.security import get_current_user
from models.interview import InterviewQuestion
from models.user import User

from pydantic import BaseModel

router = APIRouter(prefix="/admin", tags=["admin"])


async def admin_user(current_username: str = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)) -> User:
    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()
    if not user or user.role != "hr":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user


class InterviewQuestionCreate(BaseModel):
    question_text: str
    tags: str | None = None
    difficulty: str | None = None


@router.post("/interview-questions", status_code=status.HTTP_201_CREATED)
async def create_interview_question(
    payload: InterviewQuestionCreate,
    current_user: User = Depends(admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    question = InterviewQuestion(
        question_text=payload.question_text,
        tags=payload.tags,
        difficulty=payload.difficulty,
        created_by_hr_id=current_user.id,
    )
    db.add(question)
    await db.commit()
    await db.refresh(question)
    return {"msg": "Interview question created", "id": question.id}


@router.get("/platform-usage")
async def platform_usage_stats(current_user: User = Depends(admin_user)):
    # Dummy implementation - in real app, aggregate stats from DB
    return {
        "active_users": 1234,
        "daily_logins": 456,
        "career_recommendations_made": 789,
        "interviews_conducted": 34,
    }


@router.post("/send-notification")
async def send_notification(
    user_id: int,
    message: str,
    current_user: User = Depends(admin_user),
):
    # For demo, just return success
    # In real app, send via websocket or push notification service
    return {"msg": f"Notification sent to user {user_id}", "message": message}
