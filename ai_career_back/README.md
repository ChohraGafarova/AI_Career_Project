# AI Career Recommendation Platform

## Project Description
This project is an AI-driven Career Recommendation and Learning Platform designed to help users find personalized career paths based on their skills, interests, background, and preferences. It provides:

- Personalized career recommendations and salary predictions using AI/ML models.
- Detailed course roadmaps with progress tracking and bookmarking.
- Motivation tracking with motivational quotes, streaks, and reminders.
- Social features including friend requests, user search, and real-time chat.
- Interview mode featuring AI-generated interview questions, mock interviews, and HR feedback.
- Admin panel for HR users to manage interview content and monitor platform usage.
- Real-time notifications and chat via WebSocket integration.

The backend is built in Python using FastAPI with asynchronous support, AI/ML integration with TensorFlow and scikit-learn, and PostgreSQL as the main database. Redis is used for real-time messaging and pub/sub functionality. The frontend is a React application (not included in this repo) consuming the REST and WebSocket APIs.

## Features
- User registration, login, and authentication with JWT tokens.
- AI/ML-powered career path and salary prediction.
- Course management and progress tracking.
- Motivation features with reminders and email notifications.
- Social networking with user search, friend requests, and messaging.
- Interview preparation with AI feedback and HR involvement.
- Admin dashboard for content and user monitoring.
- Light and dark themes with blue-violet palette support.
- Real-time chat and notifications via WebSocket.

## Prerequisites
- Python 3.10 or higher
- PostgreSQL database server
- Redis server
- Node.js and npm (for frontend, optional)

## Installation

### Backend Setup

1. Clone this repository:
    git clone https://github.com/yourusername/ai-career-recommendation.git
    cd ai-career-recommendation

2. Install Poetry if not installed:
    curl -sSL https://install.python-poetry.org | python3 -

3. Install Python dependencies via Poetry:
    poetry install

4. Copy `.env.example` to `.env` and fill in your environment variables:
    cp .env.example .env

    Make sure to set the following environment variables appropriately:
    - DATABASE_URL (e.g., postgresql+asyncpg://user:password@localhost:5432/ai_career_db)
    - REDIS_URL (e.g., redis://localhost:6379/0)
    - JWT_SECRET_KEY (a strong secret string)
    - EMAIL_SMTP_* (your SMTP server credentials)
    - AI_MODEL_PATH (path to AI models if customized)

5. Initialize the database (tables will be created automatically on startup).

### Running the Backend

Run the FastAPI server with Uvicorn:
    poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

The API docs will be available at:
    http://localhost:8000/docs

### Frontend Setup

The React frontend is in a separate folder/repository. Clone and setup as per its README.

## Configuration

All sensitive configuration and secrets are managed via environment variables in the `.env` file.

- `DATABASE_URL`: Async PostgreSQL connection string.
- `REDIS_URL`: Redis connection string for messaging.
- `JWT_SECRET_KEY`: Secret key for JWT token signing.
- `EMAIL_SMTP_*`: SMTP server details for sending emails.
- `AI_MODEL_PATH`: Path to stored AI/ML models (optional).

## Usage Examples

- Register a new user via POST `/auth/register`.
- Login and obtain JWT token via POST `/auth/login`.
- Use the token to access protected endpoints like `/career/recommend`.
- Submit user profile data to get AI-driven career recommendations.
- Explore course lists, update progress, and bookmark courses.
- Track motivation progress and receive email reminders.
- Search for users by skill or interest and send friend requests.
- Use WebSocket endpoints for real-time chat and interview sessions.
- HR users can manage interview questions and review candidate answers.

## Troubleshooting

- Ensure PostgreSQL and Redis servers are running and accessible.
- Verify environment variables are correctly set.
- If migrations or tables are missing, restart the backend to trigger table creation.
- Check logs for detailed error messages.
- For email issues, verify SMTP credentials and server availability.
- Network/firewall settings might block WebSocket connections; ensure ports are open.

## Project Structure

- `src/` - Backend source code
  - `api/` - FastAPI routers for various features
  - `core/` - Configuration, database, security, AI models, socket manager
  - `models/` - Database models using SQLAlchemy
  - `utils/` - Validation, email service, dependency overrides
- `pyproject.toml` - Python dependency and build configuration using Poetry
- `.env.example` - Example environment variables
- `README.md` - This file

## Contribution Guidelines

- Fork the repository and create feature branches.
- Write clean, maintainable, and tested code.
- Follow PEP8 and best practices.
- Use type hints and proper error handling.
- Submit pull requests with detailed descriptions.
- Report issues and suggest improvements.

---

Thank you for using the AI Career Recommendation Platform!
