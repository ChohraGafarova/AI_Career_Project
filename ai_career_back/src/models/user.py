from typing import List, Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    Text,
    ARRAY,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Association table for user friends (self-referential many-to-many)
user_friends = Table(
    "user_friends",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("friend_id", Integer, ForeignKey("users.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(30), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    skills = Column(ARRAY(String), default=[])
    interests = Column(ARRAY(String), default=[])
    background = Column(Text, default="")
    available_time = Column(Integer, default=0)
    expected_salary = Column(Integer, default=0)
    role = Column(String(20), default="user")  # "user" or "hr"
    theme_mode = Column(String(10), default="light")  # light or dark
    is_active = Column(Boolean, default=True)

    friends = relationship(
        "User",
        secondary=user_friends,
        primaryjoin=id == user_friends.c.user_id,
        secondaryjoin=id == user_friends.c.friend_id,
        backref="friend_of",
    )

    # Additional fields for progress and preferences could be stored in JSON or another table
