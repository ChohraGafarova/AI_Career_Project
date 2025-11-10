from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import timedelta

from utils.validation import UserRegisterSchema, UserLoginSchema
from core.database import get_db_session
from models.user import User
from core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user: UserRegisterSchema, db: AsyncSession = Depends(get_db_session)):
    query = await db.execute(select(User).filter((User.username == user.username) | (User.email == user.email)))
    existing_user = query.scalars().first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password),
        role="user",
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"msg": "User registered successfully"}


@router.post("/login", response_model=TokenResponse)
async def login(form_data: UserLoginSchema, db: AsyncSession = Depends(get_db_session)):
    query = await db.execute(select(User).filter(User.username == form_data.username))
    user = query.scalars().first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    access_token_expires = timedelta(minutes=60)
    access_token = create_access_token(subject=user.username, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}
