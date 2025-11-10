from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from core.database import get_db_session
from core.security import get_current_user
from models.user import User
from models.social import FriendRequest, Message
from core.socket_manager import socket_manager

from pydantic import BaseModel

router = APIRouter(prefix="/social", tags=["social"])


class UserSearchResponse(BaseModel):
    username: str
    skills: List[str]
    interests: List[str]


class FriendRequestResponse(BaseModel):
    id: int
    from_user: str
    to_user: str
    status: str


class MessageResponse(BaseModel):
    id: int
    sender: str
    receiver: str
    content: str
    timestamp: str
    is_read: bool


@router.get("/search", response_model=List[UserSearchResponse])
async def search_users(
    query: str,
    db: AsyncSession = Depends(get_db_session),
    current_username: str = Depends(get_current_user),
):
    stmt = select(User).filter(
        (User.username.ilike(f"%{query}%")) |
        (User.skills.any(query)) |
        (User.interests.any(query))
    )
    result = await db.execute(stmt)
    users = result.scalars().all()
    return [
        UserSearchResponse(username=u.username, skills=u.skills, interests=u.interests)
        for u in users if u.username != current_username
    ]


@router.post("/friend-request", response_model=FriendRequestResponse)
async def send_friend_request(
    to_username: str,
    db: AsyncSession = Depends(get_db_session),
    current_username: str = Depends(get_current_user),
):
    if to_username == current_username:
        raise HTTPException(status_code=400, detail="Cannot send friend request to yourself")

    user_q = await db.execute(select(User).filter(User.username == current_username))
    from_user = user_q.scalars().first()
    to_user_q = await db.execute(select(User).filter(User.username == to_username))
    to_user = to_user_q.scalars().first()

    if not to_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check existing friend request or friendship
    existing_q = await db.execute(
        select(FriendRequest).filter(
            (FriendRequest.from_user_id == from_user.id) & (FriendRequest.to_user_id == to_user.id)
            | (FriendRequest.from_user_id == to_user.id) & (FriendRequest.to_user_id == from_user.id)
        )
    )
    existing = existing_q.scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Friend request already exists")

    friend_request = FriendRequest(from_user_id=from_user.id, to_user_id=to_user.id)
    db.add(friend_request)
    await db.commit()
    await db.refresh(friend_request)

    return FriendRequestResponse(
        id=friend_request.id,
        from_user=from_user.username,
        to_user=to_user.username,
        status=friend_request.status,
    )


@router.post("/friend-request/{request_id}/respond", status_code=200)
async def respond_friend_request(
    request_id: int,
    accept: bool,
    db: AsyncSession = Depends(get_db_session),
    current_username: str = Depends(get_current_user),
):
    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()

    fr_q = await db.execute(select(FriendRequest).filter(FriendRequest.id == request_id))
    friend_request = fr_q.scalars().first()

    if not friend_request:
        raise HTTPException(status_code=404, detail="Friend request not found")

    if friend_request.to_user_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to respond to this friend request")

    if accept:
        friend_request.status = "accepted"
        # Add friendship in user_friends table
        if user not in friend_request.from_user.friends:
            friend_request.from_user.friends.append(user)
        if friend_request.from_user not in user.friends:
            user.friends.append(friend_request.from_user)
    else:
        friend_request.status = "rejected"

    await db.commit()
    return {"msg": f"Friend request {'accepted' if accept else 'rejected'}"}


@router.websocket("/chat/{friend_username}")
async def websocket_chat(
    websocket: WebSocket,
    friend_username: str,
    current_username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # Validate users
    user_q = await db.execute(select(User).filter(User.username == current_username))
    user = user_q.scalars().first()
    friend_q = await db.execute(select(User).filter(User.username == friend_username))
    friend = friend_q.scalars().first()
    if not friend or not user:
        await websocket.close(code=1008)
        return

    room = f"chat_{min(user.id, friend.id)}_{max(user.id, friend.id)}"
    await socket_manager.connect(websocket, user_id=str(user.id), room=room)
    try:
        while True:
            data = await websocket.receive_text()
            # Save message
            message = Message(sender_id=user.id, receiver_id=friend.id, content=data)
            db.add(message)
            await db.commit()

            # Broadcast message to room
            await socket_manager.broadcast(f"{user.username}: {data}", room=room)
    except WebSocketDisconnect:
        socket_manager.disconnect(websocket, user_id=str(user.id), room=room)
