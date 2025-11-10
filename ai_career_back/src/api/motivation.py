from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from core.database import get_db_session
from models.motivation import MotivationQuote, UserMotivationProgress
from core.security import get_current_user
from utils.email_service import send_email

from pydantic import BaseModel

router = APIRouter(prefix="/motivation", tags=["motivation"])


class MotivationQuoteResponse(BaseModel):
    id: int
    quote_text: str
    author: str | None = None


class UserProgressResponse(BaseModel):
    streak_count: int
    achievements: str | None = None
    reminders_enabled: bool


@router.get("/quotes", response_model=List[MotivationQuoteResponse])
async def get_quotes(db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(select(MotivationQuote))
    quotes = result.scalars().all()
    return [MotivationQuoteResponse(id=q.id, quote_text=q.quote_text, author=q.author) for q in quotes]


@router.get("/progress", response_model=UserProgressResponse)
async def get_user_progress(
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    user_q = await db.execute(select(UserMotivationProgress).join("user_id").filter(UserMotivationProgress.user_id == current_username))
    progress = user_q.scalars().first()
    if not progress:
        # Return default progress
        return UserProgressResponse(streak_count=0, achievements=None, reminders_enabled=True)
    return UserProgressResponse(
        streak_count=progress.streak_count,
        achievements=progress.achievements,
        reminders_enabled=progress.reminders_enabled,
    )


@router.post("/progress", status_code=status.HTTP_200_OK)
async def update_user_progress(
    streak_count: int,
    achievements: str | None = None,
    reminders_enabled: bool = True,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    background_tasks: BackgroundTasks = None,
):
    user_q = await db.execute(select(UserMotivationProgress).filter(UserMotivationProgress.user_id == current_username))
    progress = user_q.scalars().first()

    if progress:
        progress.streak_count = streak_count
        progress.achievements = achievements
        progress.reminders_enabled = reminders_enabled
    else:
        progress = UserMotivationProgress(
            user_id=current_username,
            streak_count=streak_count,
            achievements=achievements,
            reminders_enabled=reminders_enabled,
        )
        db.add(progress)

    await db.commit()

    # Optionally send reminder email if reminders enabled and streak high
    if reminders_enabled and streak_count > 0:
        # Dummy email content
        subject = "Keep up your motivation streak!"
        recipient = current_username  # Ideally fetch user email by username
        body = f"Congratulations on your {streak_count} day streak! Keep going!"
        if background_tasks:
            background_tasks.add_task(send_email, subject, recipient, body)

    return {"msg": "User motivation progress updated"}
