from typing import List
from pydantic import BaseModel, validator, EmailStr


class UserRegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str

    @validator("username")
    def username_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError("Username must be alphanumeric")
        if len(v) < 3 or len(v) > 30:
            raise ValueError("Username length must be between 3 and 30 characters")
        return v

    @validator("password")
    def password_strong(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLoginSchema(BaseModel):
    username: str
    password: str


class CareerRequestSchema(BaseModel):
    skills: List[str]
    interests: List[str]
    background: str
    available_time: int  # in hours per week
    expected_salary: int

    @validator("available_time")
    def available_time_positive(cls, v):
        if v < 0 or v > 168:
            raise ValueError("Available time must be between 0 and 168 hours")
        return v

    @validator("expected_salary")
    def expected_salary_positive(cls, v):
        if v < 0:
            raise ValueError("Expected salary must be positive")
        return v
