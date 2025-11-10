from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from core.database import get_db_session
from core.security import get_current_user
from models.interview import InterviewQuestion, CandidateAnswer
from models.user import User
from core.ai_models import generate_interview_feedback
from core.socket_manager import socket_manager

from pydantic import BaseModel

router = APIRouter(prefix="/interview", tags=["interview"])


class InterviewQuestionResponse(BaseModel):
    id: int
    question_text: str
    tags: str | None = None
    difficulty: str | None = None


class CandidateAnswerRequest(BaseModel):
    question_id: int
    answer_text: str


class CandidateAnswerResponse(BaseModel):
    id: int
    question_id: int
    candidate_id: int
    answer_text: str
    hr_feedback: str | None = None
    submitted_at: str


@router.get("/questions", response_model=List[InterviewQuestionResponse])
async def get_interview_questions(
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(select(InterviewQuestion))
    questions = result.scalars().all()
    return [
        InterviewQuestionResponse(
            id=q.id,
            question_text=q.question_text,
            tags=q.tags,
            difficulty=q.difficulty,
        )
        for q in questions
    ]


@router.post("/submit-answer", response_model=CandidateAnswerResponse)
async def submit_answer(
    payload: CandidateAnswerRequest,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    question_q = await db.execute(select(InterviewQuestion).filter(InterviewQuestion.id == payload.question_id))
    question = question_q.scalars().first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Generate AI feedback
    feedback = await generate_interview_feedback(question.question_text, payload.answer_text)

    candidate_answer = CandidateAnswer(
        question_id=payload.question_id,
        candidate_id=user.id,
        answer_text=payload.answer_text,
        hr_feedback=feedback,
    )
    db.add(candidate_answer)
    await db.commit()
    await db.refresh(candidate_answer)

    return CandidateAnswerResponse(
        id=candidate_answer.id,
        question_id=candidate_answer.question_id,
        candidate_id=candidate_answer.candidate_id,
        answer_text=candidate_answer.answer_text,
        hr_feedback=candidate_answer.hr_feedback,
        submitted_at=str(candidate_answer.submitted_at),
    )


@router.websocket("/session/{candidate_username}")
async def interview_session(
    websocket: WebSocket,
    candidate_username: str,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # Only allow HR or candidate
    hr_user_q = await db.execute(select(User).filter(User.username == current_username))
    hr_user = hr_user_q.scalars().first()
    if hr_user.role != "hr" and current_username != candidate_username:
        await websocket.close(code=1008)
        return

    room = f"interview_{candidate_username}"
    await socket_manager.connect(websocket, user_id=current_username, room=room)
    try:
        while True:
            data = await websocket.receive_text()
            # Broadcast to room
            await socket_manager.broadcast(f"{current_username}: {data}", room=room)
    except WebSocketDisconnect:
        socket_manager.disconnect(websocket, user_id=current_username, room=room)
