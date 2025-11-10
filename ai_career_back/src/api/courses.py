from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional

from core.database import get_db_session
from models.course import Course, UserCourseProgress
from core.security import get_current_user
from models.user import User

from pydantic import BaseModel

router = APIRouter(prefix="/courses", tags=["courses"])


class CourseResponse(BaseModel):
    id: int
    course_name: str
    description: Optional[str]
    estimated_time_hours: int
    related_career: Optional[str]


class UserCourseProgressResponse(BaseModel):
    course_id: int
    completed: bool
    bookmarked: bool
    progress_percent: int


@router.get("/", response_model=List[CourseResponse])
async def list_courses(
    related_career: Optional[str] = Query(None, description="Filter by related career"),
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db_session),
):
    query = select(Course)
    if related_career:
        query = query.filter(Course.related_career == related_career)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    courses = result.scalars().all()
    return [CourseResponse(
        id=c.id,
        course_name=c.course_name,
        description=c.description,
        estimated_time_hours=c.estimated_time_hours,
        related_career=c.related_career
    ) for c in courses]


@router.post("/progress", status_code=status.HTTP_200_OK)
async def update_progress(
    course_id: int,
    completed: bool,
    bookmarked: bool,
    progress_percent: int,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    if progress_percent < 0 or progress_percent > 100:
        raise HTTPException(status_code=400, detail="Progress percent must be between 0 and 100")

    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    course_q = await db.execute(select(Course).filter(Course.id == course_id))
    course = course_q.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    progress_q = await db.execute(
        select(UserCourseProgress).filter(
            UserCourseProgress.user_id == user.id,
            UserCourseProgress.course_id == course_id,
        )
    )
    progress = progress_q.scalars().first()
    if progress:
        progress.completed = completed
        progress.bookmarked = bookmarked
        progress.progress_percent = progress_percent
    else:
        progress = UserCourseProgress(
            user_id=user.id,
            course_id=course_id,
            completed=completed,
            bookmarked=bookmarked,
            progress_percent=progress_percent,
        )
        db.add(progress)

    await db.commit()
    return {"msg": "Progress updated"}


@router.get("/progress", response_model=List[UserCourseProgressResponse])
async def get_user_progress(
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    progress_q = await db.execute(select(UserCourseProgress).filter(UserCourseProgress.user_id == user.id))
    progress_list = progress_q.scalars().all()

    return [
        UserCourseProgressResponse(
            course_id=p.course_id,
            completed=p.completed,
            bookmarked=p.bookmarked,
            progress_percent=p.progress_percent
        )
        for p in progress_list
    ]
