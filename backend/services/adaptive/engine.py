import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "adaptive_learning"
    / "learning.db"
)

# Initial BKT parameters.
P_INIT = 0.20
P_TRANSIT = 0.15
P_GUESS = 0.20
P_SLIP = 0.10

# Each quiz question measures one specific skill.
LESSON_SKILLS = {
    "beginner_1": [
        "prompt_engineering_definition",
        "llm_context",
        "ai_limitations",
    ],
    "beginner_2": [
        "prompt_context",
        "prompt_format",
        "prompt_components",
    ],
    "beginner_3": [
        "clear_instructions",
        "missing_information",
        "observable_instructions",
    ],
    "beginner_4": [
        "document_summarization",
        "brainstorming",
        "data_analysis",
    ],
    "advanced_1": [
        "prompt_iteration",
        "targeted_feedback",
        "human_verification",
    ],
    "advanced_2": [
        "few_shot_concept",
        "example_consistency",
        "example_diversity",
    ],
    "advanced_3": [
        "prompt_chaining",
        "intermediate_checkpoints",
        "multi_step_verification",
    ],
    "advanced_4": [
        "evaluation_rubrics",
        "test_set_design",
        "prompt_injection_defense",
    ],
}

LESSON_TITLES = {
    "beginner_1": "Introduction to Prompt Engineering",
    "beginner_2": "Building an Effective Prompt",
    "beginner_3": "Prompt Engineering Best Practices",
    "beginner_4": "Practical Applications",
    "advanced_1": "Iteration and Optimization",
    "advanced_2": "Few-Shot Prompting",
    "advanced_3": "Task Decomposition",
    "advanced_4": "Combining and Evaluating Techniques",
}

PREREQUISITES = {
    "beginner_1": [],
    "beginner_2": ["beginner_1"],
    "beginner_3": ["beginner_2"],
    "beginner_4": ["beginner_3"],
    "advanced_1": ["beginner_2"],
    "advanced_2": ["advanced_1"],
    "advanced_3": ["advanced_2"],
    "advanced_4": ["advanced_3"],
}


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS learning_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id TEXT NOT NULL,
                lesson_id TEXT NOT NULL,
                skill_id TEXT NOT NULL,
                question_index INTEGER NOT NULL,
                is_correct INTEGER NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 1,
                response_time_seconds REAL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_learner
            ON learning_events(learner_id, created_at)
        """)


def validate_question(lesson_id, question_index):
    skills = LESSON_SKILLS.get(lesson_id)

    if skills is None:
        raise ValueError("Unknown lesson ID.")

    if question_index < 0 or question_index >= len(skills):
        raise ValueError("Invalid question index.")

    return skills[question_index]


def update_bkt(prior, is_correct):
    """Update the probability that a learner has mastered a skill."""
    if is_correct:
        numerator = prior * (1 - P_SLIP)
        denominator = numerator + (1 - prior) * P_GUESS
    else:
        numerator = prior * P_SLIP
        denominator = numerator + (1 - prior) * (1 - P_GUESS)

    if denominator == 0:
        posterior = prior
    else:
        posterior = numerator / denominator

    # Learning may occur after the observation.
    updated = posterior + (1 - posterior) * P_TRANSIT
    return min(max(updated, 0.0), 1.0)


def record_event(
    learner_id,
    lesson_id,
    question_index,
    is_correct,
    attempts=1,
    response_time_seconds=None,
):
    if not learner_id or len(learner_id) > 100:
        raise ValueError("Invalid learner ID.")

    skill_id = validate_question(lesson_id, question_index)

    if attempts < 1 or attempts > 20:
        raise ValueError("Attempts must be between 1 and 20.")

    if response_time_seconds is not None:
        if response_time_seconds < 0 or response_time_seconds > 86400:
            raise ValueError("Invalid response time.")

    initialize_database()

    with connect() as db:
        cursor = db.execute("""
            INSERT INTO learning_events (
                learner_id, lesson_id, skill_id, question_index,
                is_correct, attempts, response_time_seconds, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            learner_id,
            lesson_id,
            skill_id,
            question_index,
            int(is_correct),
            attempts,
            response_time_seconds,
            datetime.now(timezone.utc).isoformat(),
        ))

    return {
        "event_id": cursor.lastrowid,
        "skill_id": skill_id,
    }



def record_skill_event(
    learner_id,
    skill_id,
    is_correct,
    attempts=1,
    response_time_seconds=None,
):
    """Record an independent exercise result using its skill ID."""

    if not learner_id or len(learner_id) > 100:
        raise ValueError("Invalid learner ID.")

    lesson_id = None
    question_index = None

    for current_lesson, skills in LESSON_SKILLS.items():
        if skill_id in skills:
            lesson_id = current_lesson
            question_index = skills.index(skill_id)
            break

    if lesson_id is None:
        raise ValueError("Unknown skill ID.")

    return record_event(
        learner_id=learner_id,
        lesson_id=lesson_id,
        question_index=question_index,
        is_correct=is_correct,
        attempts=attempts,
        response_time_seconds=response_time_seconds,
    )


def get_skill_mastery(learner_id):
    initialize_database()

    with connect() as db:
        rows = db.execute("""
            SELECT skill_id, is_correct, attempts, created_at
            FROM learning_events
            WHERE learner_id = ?
            ORDER BY id ASC
        """, (learner_id,)).fetchall()

    mastery = {}
    counts = {}

    for row in rows:
        skill = row["skill_id"]
        prior = mastery.get(skill, P_INIT)

        mastery[skill] = update_bkt(
            prior,
            bool(row["is_correct"])
        )

        counts[skill] = counts.get(skill, 0) + 1

    result = {}

    for lesson_skills in LESSON_SKILLS.values():
        for skill in lesson_skills:
            result[skill] = {
                "mastery": round(
                    mastery.get(skill, P_INIT) * 100, 1
                ),
                "observations": counts.get(skill, 0),
                "status": (
                    "mastered"
                    if mastery.get(skill, P_INIT) >= 0.85
                    else "developing"
                    if mastery.get(skill, P_INIT) >= 0.50
                    else "needs_practice"
                ),
            }

    return result


def get_lesson_mastery(learner_id):
    skills = get_skill_mastery(learner_id)
    result = {}

    for lesson_id, lesson_skills in LESSON_SKILLS.items():
        values = [skills[s]["mastery"] for s in lesson_skills]
        observations = sum(
            skills[s]["observations"] for s in lesson_skills
        )

        result[lesson_id] = {
            "title": LESSON_TITLES[lesson_id],
            "mastery": round(sum(values) / len(values), 1),
            "observations": observations,
            "skills": {
                skill: skills[skill] for skill in lesson_skills
            },
        }

    return result


def get_recommendations(learner_id):
    lesson_data = get_lesson_mastery(learner_id)
    recommendations = []

    for lesson_id, data in lesson_data.items():
        mastery = data["mastery"]
        observations = data["observations"]
        prerequisites = PREREQUISITES[lesson_id]

        prerequisites_ready = all(
            lesson_data[p]["mastery"] >= 70
            and lesson_data[p]["observations"] >= 3
            for p in prerequisites
        )

        if not prerequisites_ready:
            action = "LOCKED"
            reason = (
                "Complete the prerequisite lessons and demonstrate "
                "sufficient mastery before starting this lesson."
            )
        elif observations == 0:
            action = "ASSESS"
            reason = (
                "Take a short knowledge check to estimate your current level."
            )
        elif mastery >= 85 and observations >= 3:
            action = "VALIDATE_OR_SKIP"
            reason = (
                "Your estimated mastery is high. Confirm it with a short "
                "validation assessment before skipping."
            )
        elif mastery < 50:
            action = "REVIEW_AND_PRACTICE"
            reason = (
                "Some concepts need more practice before moving forward."
            )
        elif mastery < 70:
            action = "PRACTICE"
            reason = (
                "Your understanding is developing. A few targeted exercises may help."
            )
        else:
            action = "CONTINUE"
            reason = (
                "Your current mastery is promising. Continue learning and consolidate it."
            )

        recommendations.append({
            "lesson_id": lesson_id,
            "title": data["title"],
            "mastery": mastery,
            "observations": observations,
            "action": action,
            "reason": reason,
            "prerequisites_ready": prerequisites_ready,
        })

    priority = {
        "REVIEW_AND_PRACTICE": 0,
        "ASSESS": 1,
        "PRACTICE": 2,
        "CONTINUE": 3,
        "VALIDATE_OR_SKIP": 4,
        "LOCKED": 5,
    }

    recommendations.sort(
        key=lambda item: (
            priority[item["action"]],
            item["mastery"],
        )
    )

    return recommendations


def get_learner_profile(learner_id):
    initialize_database()

    with connect() as db:
        total = db.execute("""
            SELECT COUNT(*) AS total,
                   SUM(is_correct) AS correct
            FROM learning_events
            WHERE learner_id = ?
        """, (learner_id,)).fetchone()

    return {
        "learner_id": learner_id,
        "total_answers": total["total"] or 0,
        "correct_answers": total["correct"] or 0,
        "skills": get_skill_mastery(learner_id),
        "lessons": get_lesson_mastery(learner_id),
    }
