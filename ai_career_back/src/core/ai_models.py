import os
from typing import List, Dict, Any
import asyncio

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, TransformerMixin

from core.config import settings

# Dummy example pipeline for career recommendation
# In real-life scenario, you would train on proper datasets and save/load the model

class DummyScaler(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        # Assume X is a list of dicts, convert to numpy array of features
        # For demonstration, convert skill counts to numeric values
        # Here we just simulate some features
        features = []
        for x in X:
            skills_count = len(x.get("skills", []))
            interests_count = len(x.get("interests", []))
            background_len = len(x.get("background", "")) if x.get("background") else 0
            available_time = x.get("available_time", 0)
            expected_salary = x.get("expected_salary", 0)
            features.append([skills_count, interests_count, background_len, available_time, expected_salary])
        return np.array(features, dtype=np.float32)

    def fit_transform(self, X, y=None):
        return self.transform(X)


class DummyCareerModel:
    def __init__(self):
        # For demonstration, no real model
        self.pipeline = Pipeline([("scaler", DummyScaler())])

    def predict(self, X: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # X is list of user profile dicts
        features = self.pipeline.transform(X)
        results = []
        for feat in features:
            # Simple rule-based dummy recommendation
            skills, interests, background_len, available_time, expected_salary = feat
            career_options = []
            if skills >= 3 and interests >= 2:
                career_options.append({"career": "Data Scientist", "expected_salary": 90000 + skills * 2000})
            if available_time >= 10:
                career_options.append({"career": "Software Engineer", "expected_salary": 80000 + available_time * 1000})
            if background_len > 20:
                career_options.append({"career": "Product Manager", "expected_salary": 85000 + background_len * 500})

            if not career_options:
                career_options.append({"career": "Technical Support Specialist", "expected_salary": 50000})

            results.append({
                "career_options": career_options,
                "recommended_courses": [
                    {"course_name": "Intro to Python", "estimated_time_hours": 20},
                    {"course_name": "Machine Learning Basics", "estimated_time_hours": 30},
                ],
                "roadmap": [
                    "Learn Python fundamentals",
                    "Complete Machine Learning Basics",
                    "Build portfolio projects"
                ],
            })
        return results


career_recommendation_model = None


async def load_models():
    global career_recommendation_model
    # For demonstration, instantiate dummy model
    career_recommendation_model = DummyCareerModel()


async def get_career_recommendations(user_profiles: List[dict]) -> List[dict]:
    if career_recommendation_model is None:
        await load_models()
    return career_recommendation_model.predict(user_profiles)


# Interview feedback dummy AI

async def generate_interview_feedback(question: str, answer: str) -> str:
    # Dummy feedback logic
    answer_length = len(answer)
    if answer_length < 20:
        return "Your answer is too short, try to elaborate more on your experience."
    elif "experience" in answer.lower() or "project" in answer.lower():
        return "Good answer, you provided relevant experience."
    else:
        return "Try to provide more concrete examples related to the question."
