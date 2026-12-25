import logging

from backend.services.adaptive.engine import (
    LESSON_SKILLS,
    get_skill_mastery,
    get_recommendations,
    record_skill_event,
)

from backend.services.adaptive.exercise_bank import (
    get_exercises_for_skill,
    get_exercise_by_id,
)

from backend.services.adaptive.exercise_generator import (
    generate_exercise,
    get_generated_exercise_by_id,
)


logger = logging.getLogger(__name__)


def get_recommended_difficulty(skill):
    """Choose exercise difficulty from observed BKT mastery."""

    if skill["observations"] == 0:
        return "easy"

    mastery = skill["mastery"]

    if mastery < 50:
        return "easy"
    elif mastery < 70:
        return "medium"
    elif mastery < 85:
        return "hard"

    return None


def explain_exercise_selection(skill, difficulty):
    """Explain why an exercise was selected for the learner."""

    observations = skill["observations"]
    mastery = skill["mastery"]

    if observations == 0:
        return {
            "reason_code": "NOT_ASSESSED",
            "reason": (
                "This skill has not been assessed yet. "
                "An introductory exercise was selected "
                "to understand your current level."
            ),
            "mastery_status": "Not assessed yet",
            "learning_objective": (
                "Establish an initial understanding of this skill."
            ),
            "next_goal": (
                "Complete this exercise to establish your "
                "initial skill mastery estimate."
            ),
        }

    if mastery < 50:
        return {
            "reason_code": "NEEDS_PRACTICE",
            "reason": (
                "Your previous answers indicate that this skill "
                "needs more practice."
            ),
            "mastery_status": "Needs practice",
            "learning_objective": (
                "Strengthen your understanding of this skill "
                "through foundational practice."
            ),
            "next_goal": (
                "Improve your understanding before moving "
                "to more challenging exercises."
            ),
        }

    if mastery < 70:
        return {
            "reason_code": "DEVELOPING",
            "reason": (
                "Your previous answers show progress, "
                "but this skill still needs reinforcement."
            ),
            "mastery_status": "Developing",
            "learning_objective": (
                "Consolidate your understanding through "
                "additional practice."
            ),
            "next_goal": (
                "Build greater consistency before attempting "
                "advanced exercises."
            ),
        }

    if mastery < 85:
        return {
            "reason_code": "READY_FOR_CHALLENGE",
            "reason": (
                "Your estimated mastery indicates that "
                "you are ready for a more challenging exercise."
            ),
            "mastery_status": "Progressing well",
            "learning_objective": (
                "Apply your knowledge to more demanding situations."
            ),
            "next_goal": (
                "Demonstrate consistent understanding "
                "to validate this skill."
            ),
        }

    return {
        "reason_code": "HIGH_MASTERY",
        "reason": (
            "Your estimated mastery is high. "
            "This skill may be ready for validation."
        ),
        "mastery_status": "High estimated mastery",
        "learning_objective": (
            "Validate your understanding of this skill."
        ),
        "next_goal": (
            "Maintain your understanding and apply it "
            "in more complex situations."
        ),
    }


def _build_exercise_item(
    exercise,
    lesson_id,
    skill_id,
    difficulty,
    skill,
    source="static",
):
    """Build the public exercise structure without exposing the answer."""

    explanation = explain_exercise_selection(skill, difficulty)

    return {
        "exercise_id": exercise.get("id", exercise.get("exercise_id")),
        "lesson_id": lesson_id,
        "skill_id": skill_id,
        "difficulty": difficulty,
        "mastery": skill["mastery"],
        "observations": skill["observations"],
        "question": exercise["question"],
        "options": exercise["options"],
        "hint": exercise["hint"],
        "source": source,
        "priority": (
            0 if skill["observations"] > 0 else 1
        ),
        **explanation,
    }


def get_adaptive_exercises(learner_id, limit=5):
    """Select adaptive exercises and generate one AI exercise per session."""

    if (
        not isinstance(learner_id, str)
        or not learner_id.strip()
        or len(learner_id) > 100
    ):
        raise ValueError("Invalid learner ID.")

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Invalid exercise limit.")

    if limit < 1 or limit > 20:
        raise ValueError("Invalid exercise limit.")

    mastery_data = get_skill_mastery(learner_id)
    recommendations = get_recommendations(learner_id)

    unlocked_lessons = {
        item["lesson_id"]
        for item in recommendations
        if item["action"] != "LOCKED"
    }

    candidates = []

    for lesson_id, skill_ids in LESSON_SKILLS.items():
        if lesson_id not in unlocked_lessons:
            continue

        for skill_id in skill_ids:
            skill = mastery_data[skill_id]
            difficulty = get_recommended_difficulty(skill)

            if difficulty is None:
                continue

            available = get_exercises_for_skill(
                skill_id,
                difficulty,
            )

            for exercise in available:
                candidates.append(
                    _build_exercise_item(
                        exercise=exercise,
                        lesson_id=lesson_id,
                        skill_id=skill_id,
                        difficulty=difficulty,
                        skill=skill,
                    )
                )

    candidates.sort(
        key=lambda item: (
            item["priority"],
            item["mastery"],
            item["observations"],
        )
    )

    selected = []
    seen_skills = set()

    for item in candidates:
        if item["skill_id"] in seen_skills:
            continue

        selected.append(item)
        seen_skills.add(item["skill_id"])

        if len(selected) >= limit:
            break

    # Assess unobserved skills if no other exercise was selected.
    if not selected:
        for lesson_id, skill_ids in LESSON_SKILLS.items():
            if lesson_id not in unlocked_lessons:
                continue

            for skill_id in skill_ids:
                skill = mastery_data[skill_id]

                if skill["observations"] != 0:
                    continue

                available = get_exercises_for_skill(
                    skill_id,
                    "easy",
                )

                if not available:
                    continue

                selected.append(
                    _build_exercise_item(
                        exercise=available[0],
                        lesson_id=lesson_id,
                        skill_id=skill_id,
                        difficulty="easy",
                        skill=skill,
                    )
                )

                if len(selected) >= limit:
                    break

            if len(selected) >= limit:
                break

    # Replace only the first static exercise with a Gemini exercise.
    # If generation fails, the original static exercise remains available.
    if selected:
        first = selected[0]

        try:
            generated = generate_exercise(
                learner_id=learner_id,
                skill_id=first["skill_id"],
                difficulty=first["difficulty"],
            )

            selected[0] = {
                **first,
                "exercise_id": generated["id"],
                "question": generated["question"],
                "options": generated["options"],
                "hint": generated["hint"],
                "source": "ai",
            }

            logger.info(
                "Generated AI exercise %s for learner.",
                generated["id"],
            )

        except Exception:
            logger.exception(
                "AI exercise generation failed. "
                "Keeping the static exercise as fallback."
            )

    return selected


def submit_adaptive_answer(
    learner_id,
    exercise_id,
    selected_answer,
    response_time_seconds=None,
):
    """Validate an exercise and update the learner's BKT model."""

    if (
        not isinstance(learner_id, str)
        or not learner_id.strip()
        or len(learner_id) > 100
    ):
        raise ValueError("Invalid learner ID.")

    if not isinstance(exercise_id, str) or not exercise_id.strip():
        raise ValueError("Invalid exercise ID.")

    # AI exercises are retrieved from persistent storage.
    if exercise_id.startswith("ai_"):
        exercise = get_generated_exercise_by_id(exercise_id)

        if exercise is None:
            raise ValueError("Generated exercise not found.")

        if exercise["learner_id"] != learner_id:
            raise ValueError(
                "This exercise does not belong to this learner."
            )

    else:
        exercise = get_exercise_by_id(exercise_id)

        if exercise is None:
            raise ValueError("Exercise not found.")

    if (
        not isinstance(selected_answer, int)
        or isinstance(selected_answer, bool)
    ):
        raise ValueError("Invalid answer.")

    if (
        selected_answer < 0
        or selected_answer >= len(exercise["options"])
    ):
        raise ValueError("Invalid answer.")

    is_correct = selected_answer == exercise["answer"]

    event = record_skill_event(
        learner_id=learner_id,
        skill_id=exercise["skill_id"],
        is_correct=is_correct,
        attempts=1,
        response_time_seconds=response_time_seconds,
    )

    updated_mastery = get_skill_mastery(learner_id)[
        event["skill_id"]
    ]

    return {
        "status": "success",
        "is_correct": is_correct,
        "correct_answer": exercise["answer"],
        "explanation": exercise["explanation"],
        "skill_id": event["skill_id"],
        "mastery": updated_mastery["mastery"],
        "observations": updated_mastery["observations"],
        "difficulty": exercise["difficulty"],
    }
