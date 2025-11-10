from pydantic import Field, EmailStr
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    REDIS_URL: str = Field(..., env="REDIS_URL")

    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field("HS256", env="JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(60, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    EMAIL_SMTP_HOST: str = Field(..., env="EMAIL_SMTP_HOST")
    EMAIL_SMTP_PORT: int = Field(..., env="EMAIL_SMTP_PORT")
    EMAIL_SMTP_USER: EmailStr = Field(..., env="EMAIL_SMTP_USER")
    EMAIL_SMTP_PASSWORD: str = Field(..., env="EMAIL_SMTP_PASSWORD")

    AI_MODEL_PATH: str = Field("./models/career_recommendation_model", env="AI_MODEL_PATH")

    class Config:
        env_file = "default_25_11_09_12_52_45\src\.env"
        env_file_encoding = "utf-8"

settings = Settings()
