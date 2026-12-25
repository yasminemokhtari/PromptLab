import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.services.lessons_data import LESSONS
from backend.services.rag_service import answer_question, get_rag_status


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="PromptLab API",
    description="Backend API for the PromptLab learning platform.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=4000,
        description="Learner's question for Nova"
    )
    learner_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Anonymous individual learner identifier"
    )

@app.get("/")
def root():
    return {
        "message": "Welcome to PromptLab API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "PromptLab",
        "backend": "FastAPI"
    }


@app.get("/api/learning-paths")
def get_learning_paths():
    return [
        {
            "level": level,
            "number_of_lessons": len(lessons),
            "lessons": [
                {
                    "id": lesson["id"],
                    "title": lesson["title"],
                    "description": lesson["description"]
                }
                for lesson in lessons
            ]
        }
        for level, lessons in LESSONS.items()
    ]


@app.get("/api/lessons")
def get_lessons(level: str):
    selected_level = next(
        (
            key for key in LESSONS
            if key.lower() == level.lower()
        ),
        None
    )

    if selected_level is None:
        raise HTTPException(
            status_code=404,
            detail="Learning level not found."
        )

    return {
        "level": selected_level,
        "lessons": LESSONS[selected_level]
    }


@app.get("/api/lessons/{lesson_id}")
def get_lesson(lesson_id: str):
    for level, lessons in LESSONS.items():
        for lesson in lessons:
            if lesson["id"] == lesson_id:
                return {
                    "level": level,
                    "lesson": lesson
                }

    raise HTTPException(
        status_code=404,
        detail="Lesson not found."
    )


# ============================================================
# RAG ENDPOINTS
# ============================================================

@app.get("/api/rag/status")
def rag_status():
    return get_rag_status()


@app.post("/api/ask")
def ask_nova(request: AskRequest):
    try:
        adaptive_context = None

        if request.learner_id:
            profile = get_learner_profile(request.learner_id)
            recommendations = get_recommendations(request.learner_id)

            # Only communicate skills supported by observations.
            observed_skills = {
                skill_id: {
                    "mastery": data["mastery"],
                    "observations": data["observations"],
                }
                for skill_id, data in profile["skills"].items()
                if data["observations"] > 0
            }

            # Exclude locked lessons from immediate guidance.
            available_recommendations = [
                {
                    "lesson_id": item["lesson_id"],
                    "title": item["title"],
                    "action": item["action"],
                    "reason": item["reason"],
                    "mastery": item["mastery"],
                    "observations": item["observations"],
                }
                for item in recommendations
                if item["action"] != "LOCKED"
            ][:3]

            adaptive_context = {
                "total_answers": profile["total_answers"],
                "correct_answers": profile["correct_answers"],
                "skills": observed_skills,
                "recommendations": available_recommendations,
            }

        result = answer_question(
            request.question,
            adaptive_context=adaptive_context
        )

        return {
            "status": "success",
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception:
        logger.exception("Nova RAG request failed.")
        raise HTTPException(
            status_code=500,
            detail="Nova could not process the question. Check the backend logs."
        )


# ============================================================
# INDIVIDUAL ADAPTIVE LEARNING
# ============================================================

from typing import Optional
from backend.services.adaptive.engine import (
    record_event,
    get_learner_profile,
    get_recommendations,
)


class AdaptiveEventRequest(BaseModel):
    learner_id: str = Field(min_length=1, max_length=100)
    lesson_id: str
    question_index: int = Field(ge=0, le=20)
    is_correct: bool
    attempts: int = Field(default=1, ge=1, le=20)
    response_time_seconds: Optional[float] = Field(
        default=None, ge=0, le=86400
    )


@app.post("/api/adaptive/event")
def create_adaptive_event(request: AdaptiveEventRequest):
    try:
        result = record_event(
            learner_id=request.learner_id,
            lesson_id=request.lesson_id,
            question_index=request.question_index,
            is_correct=request.is_correct,
            attempts=request.attempts,
            response_time_seconds=request.response_time_seconds,
        )
        return {
            "status": "success",
            "message": "Learning event recorded.",
            **result,
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/api/adaptive/profile")
def adaptive_profile(learner_id: str):
    return get_learner_profile(learner_id)


@app.get("/api/adaptive/recommendations")
def adaptive_recommendations(learner_id: str):
    return {
        "learner_id": learner_id,
        "recommendations": get_recommendations(learner_id),
    }


# ============================================================
# ADAPTIVE PRACTICE
# ============================================================

from backend.services.adaptive.practice import (
    get_adaptive_exercises,
    submit_adaptive_answer,
)


class AdaptivePracticeAnswerRequest(BaseModel):
    learner_id: str = Field(min_length=1, max_length=100)
    exercise_id: str = Field(min_length=1, max_length=100)
    selected_answer: int = Field(ge=0, le=3)
    response_time_seconds: Optional[float] = Field(
        default=None, ge=0, le=86400
    )


@app.get("/api/adaptive/practice")
def adaptive_practice(learner_id: str):
    try:
        return {
            "learner_id": learner_id,
            "exercises": get_adaptive_exercises(learner_id),
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/api/adaptive/practice/answer")
def adaptive_practice_answer(request: AdaptivePracticeAnswerRequest):
    try:
        return submit_adaptive_answer(
            learner_id=request.learner_id,
            exercise_id=request.exercise_id,
            selected_answer=request.selected_answer,
            response_time_seconds=request.response_time_seconds,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))