from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models import User, QuizResult
from schemas import QuizSubmit, QuizResultOut
from auth import get_current_user
from typing import List, Dict, Any

router = APIRouter()

QUIZ_QUESTIONS = [
    {
        "id": "current_role",
        "question": "What best describes your current role?",
        "type": "single_choice",
        "options": ["Student", "Junior Developer", "Mid-level Developer", "Senior Developer",
                    "Manager/Lead", "Data Analyst", "Designer", "DevOps/SRE", "Other"]
    },
    {
        "id": "primary_language",
        "question": "Which programming languages do you currently use?",
        "type": "multi_choice",
        "options": ["Python", "JavaScript", "TypeScript", "Java", "C#", "Go", "Rust",
                    "Ruby", "PHP", "Swift", "Kotlin", "None"]
    },
    {
        "id": "career_goal",
        "question": "What is your primary career goal?",
        "type": "single_choice",
        "options": ["Data Scientist", "Full Stack Developer", "Cloud Architect",
                    "Product Manager", "Cybersecurity Analyst", "AI/ML Engineer",
                    "DevOps Engineer", "Mobile Developer", "Blockchain Developer", "Data Engineer"]
    },
    {
        "id": "industry",
        "question": "Which industry are you in or targeting?",
        "type": "single_choice",
        "options": ["Technology", "Finance", "Healthcare", "Marketing", "Education", "Manufacturing", "Other"]
    },
    {
        "id": "experience_years",
        "question": "How many years of professional experience do you have?",
        "type": "single_choice",
        "options": ["0-1 years", "1-3 years", "3-5 years", "5-10 years", "10+ years"]
    },
    {
        "id": "learning_style",
        "question": "How do you prefer to learn?",
        "type": "single_choice",
        "options": ["Video courses", "Books/docs", "Hands-on projects", "Bootcamps", "Mixed"]
    },
    {
        "id": "weekly_hours",
        "question": "How many hours per week can you dedicate to learning?",
        "type": "single_choice",
        "options": ["1-3 hours", "3-5 hours", "5-10 hours", "10-20 hours", "20+ hours"]
    },
    {
        "id": "current_skills",
        "question": "Which of these skills do you already have intermediate+ knowledge in?",
        "type": "multi_choice",
        "options": ["Git", "SQL", "REST APIs", "Docker", "Linux", "Cloud (AWS/Azure/GCP)",
                    "Machine Learning", "React/Vue/Angular", "Node.js", "Data Analysis",
                    "CI/CD", "Kubernetes", "None of the above"]
    },
    {
        "id": "biggest_challenge",
        "question": "What is your biggest challenge right now?",
        "type": "single_choice",
        "options": ["Keeping up with tech trends", "Landing a better job",
                    "Getting a promotion", "Switching careers",
                    "Building a product", "Academic/research goals"]
    },
    {
        "id": "salary_goal",
        "question": "Is increasing your salary a primary motivation?",
        "type": "single_choice",
        "options": ["Yes, top priority", "Yes, important but not only reason",
                    "Somewhat", "Not really"]
    }
]


@router.get("/questions")
async def get_quiz_questions():
    return QUIZ_QUESTIONS


def _process_quiz_answers(answers: List[Dict[str, Any]]) -> Dict:
    """Extract profile and detected skills from quiz answers."""
    answers_map = {a["question_id"]: a["answer"] for a in answers}

    detected_skills = []
    if "current_skills" in answers_map:
        current_skills = answers_map["current_skills"]
        if isinstance(current_skills, list):
            detected_skills.extend([s for s in current_skills if s != "None of the above"])

    if "primary_language" in answers_map:
        langs = answers_map["primary_language"]
        if isinstance(langs, list):
            detected_skills.extend([l for l in langs if l != "None"])

    # Map experience
    exp_map = {"0-1 years": 0, "1-3 years": 2, "3-5 years": 4, "5-10 years": 7, "10+ years": 12}
    experience_years = exp_map.get(answers_map.get("experience_years", "1-3 years"), 2)

    # Map weekly hours
    hours_map = {"1-3 hours": 2, "3-5 hours": 4, "5-10 hours": 7, "10-20 hours": 15, "20+ hours": 25}
    weekly_hours = hours_map.get(answers_map.get("weekly_hours", "3-5 hours"), 4)

    # Learning style
    style_map = {
        "Video courses": "visual", "Books/docs": "reading",
        "Hands-on projects": "kinesthetic", "Bootcamps": "immersive", "Mixed": "mixed"
    }
    learning_style = style_map.get(answers_map.get("learning_style", "Mixed"), "mixed")

    career_profile = answers_map.get("career_goal", "")

    return {
        "detected_skills": list(set(detected_skills)),
        "career_profile": career_profile,
        "experience_years": experience_years,
        "weekly_hours": weekly_hours,
        "learning_style": learning_style,
        "industry": answers_map.get("industry", "Technology"),
        "career_goal": answers_map.get("career_goal", ""),
    }


@router.post("/submit", response_model=QuizResultOut)
async def submit_quiz(
    quiz_data: QuizSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    answers_list = [{"question_id": a.question_id, "answer": a.answer} for a in quiz_data.answers]
    processed = _process_quiz_answers(answers_list)

    # Update user profile from quiz
    current_user.experience_years = processed["experience_years"]
    current_user.available_hours_per_week = processed["weekly_hours"]
    current_user.learning_style = processed["learning_style"]
    current_user.industry = processed["industry"]
    current_user.career_goal = processed["career_goal"]

    quiz_result = QuizResult(
        user_id=current_user.id,
        answers=answers_list,
        detected_skills=processed["detected_skills"],
        career_profile=processed["career_profile"]
    )
    db.add(quiz_result)
    await db.commit()
    await db.refresh(quiz_result)
    return quiz_result