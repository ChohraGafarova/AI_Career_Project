from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager

# Import modules relative to src
from core.database import engine
from core.ai_models import load_models
from api import auth, career, courses, motivation, social, interview, admin
from models import (
    user,
    career_recommendation,
    course,
    motivation as motivation_model,
    social as social_model,
    interview as interview_model
)

# Lifespan handler replaces @app.on_event("startup")
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create DB tables
    async with engine.begin() as conn:
        await conn.run_sync(user.Base.metadata.create_all)
        await conn.run_sync(career_recommendation.Base.metadata.create_all)
        await conn.run_sync(course.Base.metadata.create_all)
        await conn.run_sync(motivation_model.Base.metadata.create_all)
        await conn.run_sync(social_model.Base.metadata.create_all)
        await conn.run_sync(interview_model.Base.metadata.create_all)
    # Load AI Models
    await load_models()
    yield  # Application runs here
    # Shutdown code (if needed) goes here

app = FastAPI(title="AI Career Recommendation Platform", version="1.0.0", lifespan=lifespan)

# CORS
origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(career.router)
app.include_router(courses.router)
app.include_router(motivation.router)
app.include_router(social.router)
app.include_router(interview.router)
app.include_router(admin.router)

# Run server
def run():
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    run()
