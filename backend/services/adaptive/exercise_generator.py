import json
import re
import uuid
from datetime import datetime, timezone

from .engine import connect, initialize_database, LESSON_SKILLS


DIFFICULTIES = {"easy", "medium", "hard"}


def initialize_generated_exercises_table():
    """Create persistent storage for AI-generated exercises."""
    initialize_database()

    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS generated_exercises (
                exercise_id TEXT PRIMARY KEY,
                learner_id TEXT NOT NULL,
                skill_id TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question TEXT NOT NULL,
                options_json TEXT NOT NULL,
                answer INTEGER NOT NULL,
                explanation TEXT NOT NULL,
                hint TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_generated_exercises_learner
            ON generated_exercises(learner_id, created_at)
        """)


def _validate_skill(skill_id):
    known_skills = {
        skill
        for skills in LESSON_SKILLS.values()
        for skill in skills
    }

    if skill_id not in known_skills:
        raise ValueError(f"Unknown skill_id: {skill_id}")


def _build_prompt(skill_id, difficulty):
    skill_name = skill_id.replace("_", " ")

    difficulty_guidance = {
        "easy": "Test basic understanding using a clear and direct question.",
        "medium": "Require the learner to apply the concept in a practical situation.",
        "hard": "Require deeper reasoning, analysis, or evaluation of a realistic situation.",
    }

    return f"""
You are an expert educational assessment designer.

Create ONE original multiple-choice exercise in English
for a Prompt Engineering learning platform.

Target skill: {skill_name}
Difficulty: {difficulty}

Difficulty guidance:
{difficulty_guidance[difficulty]}

Requirements:
- The question must assess the target skill directly.
- Use clear, precise, educational English.
- Create exactly four distinct answer options.
- Exactly one option must be correct.
- Incorrect options must be plausible but clearly incorrect.
- Do not use "All of the above" or "None of the above".
- Provide a concise explanation of the correct answer.
- Provide a useful hint without revealing the answer.
- Avoid ambiguous wording and trick questions.
- Do not repeat a generic definition if a practical question
  would better assess the skill.

Return ONLY a valid JSON object with this exact structure:
{{
  "question": "Question text",
  "options": [
    "Option 1",
    "Option 2",
    "Option 3",
    "Option 4"
  ],
  "answer": 0,
  "explanation": "Explanation of the correct answer.",
  "hint": "A helpful hint."
}}

The answer field must be an integer from 0 to 3,
representing the index of the correct option.
"""


def _parse_response(response_text):
    if not response_text or not response_text.strip():
        raise ValueError("Gemini returned an empty response.")

    cleaned = response_text.strip()

    # Remove optional Markdown code fences.
    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {error}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("Generated exercise must be a JSON object.")

    question = data.get("question")
    options = data.get("options")
    answer = data.get("answer")
    explanation = data.get("explanation")
    hint = data.get("hint")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Generated question is missing.")

    if (
        not isinstance(options, list)
        or len(options) != 4
        or not all(isinstance(option, str) and option.strip() for option in options)
    ):
        raise ValueError("Exercise must contain exactly four non-empty options.")

    if len({option.strip().casefold() for option in options}) != 4:
        raise ValueError("Exercise options must be distinct.")

    if isinstance(answer, bool) or not isinstance(answer, int):
        raise ValueError("Answer must be an integer.")

    if answer not in range(4):
        raise ValueError("Answer index must be between 0 and 3.")

    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("Explanation is missing.")

    if not isinstance(hint, str) or not hint.strip():
        raise ValueError("Hint is missing.")

    return {
        "question": question.strip(),
        "options": [option.strip() for option in options],
        "answer": answer,
        "explanation": explanation.strip(),
        "hint": hint.strip(),
    }


def save_generated_exercise(learner_id, skill_id, difficulty, exercise):
    initialize_generated_exercises_table()

    exercise_id = f"ai_{uuid.uuid4().hex}"
    created_at = datetime.now(timezone.utc).isoformat()

    with connect() as db:
        db.execute("""
            INSERT INTO generated_exercises (
                exercise_id,
                learner_id,
                skill_id,
                difficulty,
                question,
                options_json,
                answer,
                explanation,
                hint,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            exercise_id,
            learner_id,
            skill_id,
            difficulty,
            exercise["question"],
            json.dumps(exercise["options"], ensure_ascii=False),
            exercise["answer"],
            exercise["explanation"],
            exercise["hint"],
            created_at,
        ))

    return {
        "id": exercise_id,
        "learner_id": learner_id,
        "skill_id": skill_id,
        "difficulty": difficulty,
        **exercise,
        "created_at": created_at,
    }


def get_generated_exercise_by_id(exercise_id):
    initialize_generated_exercises_table()

    with connect() as db:
        row = db.execute("""
            SELECT *
            FROM generated_exercises
            WHERE exercise_id = ?
        """, (exercise_id,)).fetchone()

    if row is None:
        return None

    return {
        "id": row["exercise_id"],
        "learner_id": row["learner_id"],
        "skill_id": row["skill_id"],
        "difficulty": row["difficulty"],
        "question": row["question"],
        "options": json.loads(row["options_json"]),
        "answer": row["answer"],
        "explanation": row["explanation"],
        "hint": row["hint"],
        "created_at": row["created_at"],
    }


def generate_exercise(learner_id, skill_id, difficulty):
    """Generate, validate, and persist one adaptive MCQ using Gemini."""

    if not isinstance(learner_id, str) or not learner_id.strip():
        raise ValueError("A valid learner_id is required.")

    _validate_skill(skill_id)

    if difficulty not in DIFFICULTIES:
        raise ValueError(
            "Difficulty must be easy, medium, or hard."
        )

    # Import lazily to avoid initializing the RAG service
    # when this module is imported.
    from backend.services.rag_service import (
        get_resources,
        GEMINI_MODEL,
        FALLBACK_GEMINI_MODEL,
    )

    resources = get_resources()
    gemini_client = resources.get("gemini_client")

    if gemini_client is None:
        raise RuntimeError("Gemini client is not available.")

    prompt = _build_prompt(skill_id, difficulty)

    try:
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

    except Exception as exc:
        error_code = getattr(exc, "code", None)

        if error_code != 503 and "503" not in str(exc):
            raise

        print(
            f"Gemini primary model unavailable (503). "
            f"Trying fallback: {FALLBACK_GEMINI_MODEL}"
        )

        response = gemini_client.models.generate_content(
            model=FALLBACK_GEMINI_MODEL,
            contents=prompt,
        )

    exercise = _parse_response(response.text)

    return save_generated_exercise(
        learner_id=learner_id,
        skill_id=skill_id,
        difficulty=difficulty,
        exercise=exercise,
    )
