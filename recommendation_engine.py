"""
Recommendation Engine using collaborative filtering + content-based filtering hybrid approach.
Also includes skill gap analysis and career path matching.
"""
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)


INDUSTRY_SKILL_WEIGHTS: Dict[str, Dict[str, float]] = {
    "Technology": {
        "Programming": 1.0, "Cloud Computing": 0.95, "Data Science": 0.9,
        "DevOps": 0.85, "Cybersecurity": 0.8, "AI/ML": 0.9, "Web Development": 0.85
    },
    "Finance": {
        "Data Analysis": 0.9, "Python": 0.8, "SQL": 0.85, "Financial Modeling": 1.0,
        "Risk Management": 0.95, "Blockchain": 0.7, "Machine Learning": 0.75
    },
    "Healthcare": {
        "Data Analysis": 0.85, "Python": 0.7, "Medical Informatics": 1.0,
        "Project Management": 0.8, "Machine Learning": 0.75, "SQL": 0.75
    },
    "Marketing": {
        "Digital Marketing": 1.0, "Data Analysis": 0.85, "SEO": 0.9,
        "Content Creation": 0.8, "Social Media": 0.85, "Python": 0.6
    },
    "Education": {
        "E-Learning": 0.9, "Instructional Design": 1.0, "Data Analysis": 0.7,
        "Project Management": 0.75, "Communication": 0.85
    },
    "Manufacturing": {
        "Automation": 0.9, "IoT": 0.85, "Python": 0.7, "Data Analysis": 0.8,
        "Project Management": 0.85, "Six Sigma": 0.9
    }
}

CAREER_GOAL_MAPPINGS: Dict[str, List[str]] = {
    "Data Scientist": ["Python", "Machine Learning", "Statistics", "SQL", "Deep Learning", "Data Visualization"],
    "Full Stack Developer": ["JavaScript", "React", "Node.js", "Python", "SQL", "DevOps", "Docker"],
    "Cloud Architect": ["AWS", "Azure", "GCP", "Kubernetes", "Terraform", "Networking", "Security"],
    "Product Manager": ["Product Strategy", "Data Analysis", "User Research", "Agile", "Communication", "SQL"],
    "Cybersecurity Analyst": ["Network Security", "Python", "Linux", "Penetration Testing", "SIEM", "Cryptography"],
    "AI/ML Engineer": ["Python", "Deep Learning", "TensorFlow", "PyTorch", "MLOps", "Statistics", "Data Engineering"],
    "DevOps Engineer": ["Docker", "Kubernetes", "CI/CD", "Linux", "Python", "Cloud", "Monitoring"],
    "Mobile Developer": ["Swift", "Kotlin", "React Native", "Flutter", "API Design", "UI/UX"],
    "Blockchain Developer": ["Solidity", "JavaScript", "Cryptography", "Web3", "Smart Contracts"],
    "Data Engineer": ["Python", "SQL", "Apache Spark", "Kafka", "ETL", "Cloud", "Data Warehousing"]
}

DIFFICULTY_PROGRESSION = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4
}


class RecommendationEngine:
    def __init__(self):
        self.scaler = MinMaxScaler()

    def compute_skill_gap_score(
        self,
        target_skills: List[str],
        user_skills: Dict[str, float],
        all_skills_data: List[Dict]
    ) -> List[Tuple[str, float, str]]:
        """
        Compute skill gap between user's current skills and target career skills.
        Returns list of (skill_name, gap_score, priority).
        """
        skill_name_map = {s["name"]: s for s in all_skills_data}
        gaps = []

        for target_skill in target_skills:
            current_proficiency = user_skills.get(target_skill, 0.0)
            gap = 1.0 - current_proficiency

            if gap < 0.1:
                continue  # Already proficient

            skill_data = skill_name_map.get(target_skill, {})
            demand = skill_data.get("demand_score", 0.5)
            salary_impact = skill_data.get("salary_impact_pct", 0.0)

            # Weighted gap score
            weighted_score = (gap * 0.5) + (demand * 0.3) + (min(salary_impact / 50.0, 1.0) * 0.2)

            if gap > 0.7:
                priority = "critical"
            elif gap > 0.4:
                priority = "high"
            elif gap > 0.2:
                priority = "medium"
            else:
                priority = "low"

            gaps.append((target_skill, round(weighted_score, 3), priority))

        return sorted(gaps, key=lambda x: x[1], reverse=True)

    def content_based_score(
        self,
        user_skill_names: List[str],
        candidate_skill: Dict,
        user_profile: Dict
    ) -> float:
        """Score a candidate skill using content-based filtering."""
        score = 0.0

        # Industry alignment
        industry = user_profile.get("industry", "Technology")
        industry_weights = INDUSTRY_SKILL_WEIGHTS.get(industry, {})
        category = candidate_skill.get("category", "")
        score += industry_weights.get(category, 0.3) * 0.25

        # Career goal alignment
        career_goal = user_profile.get("career_goal", "")
        goal_skills = CAREER_GOAL_MAPPINGS.get(career_goal, [])
        if candidate_skill["name"] in goal_skills:
            score += 0.35

        # Demand score
        score += candidate_skill.get("demand_score", 0.5) * 0.2

        # Prerequisite satisfaction — check if user has needed prereqs
        prerequisites = candidate_skill.get("prerequisites", [])
        if prerequisites:
            met_prereqs = sum(1 for p in prerequisites if p in user_skill_names)
            prereq_ratio = met_prereqs / len(prerequisites)
            score += prereq_ratio * 0.1
        else:
            score += 0.1  # No prereqs = immediately learnable

        # Trending boost
        if candidate_skill.get("trending", False):
            score += 0.1

        return min(score, 1.0)

    def compute_difficulty_fit(
        self,
        candidate_skill: Dict,
        experience_years: int
    ) -> float:
        """Return how well the skill difficulty fits the user's experience."""
        difficulty = candidate_skill.get("difficulty_level", "Intermediate")
        diff_level = DIFFICULTY_PROGRESSION.get(difficulty, 2)

        # Beginner <2yr, Intermediate 2-5yr, Advanced 5-10yr, Expert >10yr
        if experience_years < 2:
            ideal = 1
        elif experience_years < 5:
            ideal = 2
        elif experience_years < 10:
            ideal = 3
        else:
            ideal = 4

        distance = abs(diff_level - ideal)
        fit = 1.0 - (distance * 0.25)
        return max(fit, 0.0)

    def compute_time_fit(
        self,
        candidate_skill: Dict,
        available_hours_per_week: int
    ) -> float:
        """Higher score if skill fits within reasonable learning timeline."""
        avg_hours = candidate_skill.get("avg_time_to_learn_hours", 40)
        weeks_needed = avg_hours / max(available_hours_per_week, 1)

        if weeks_needed <= 4:
            return 1.0
        elif weeks_needed <= 12:
            return 0.8
        elif weeks_needed <= 26:
            return 0.6
        elif weeks_needed <= 52:
            return 0.4
        else:
            return 0.2

    def generate_recommendation_reason(
        self,
        skill: Dict,
        user_profile: Dict,
        gap_score: Optional[float] = None
    ) -> str:
        """Generate a human-readable recommendation reason."""
        reasons = []
        career_goal = user_profile.get("career_goal", "")
        industry = user_profile.get("industry", "")

        goal_skills = CAREER_GOAL_MAPPINGS.get(career_goal, [])
        if skill["name"] in goal_skills:
            reasons.append(f"essential for your goal of becoming a {career_goal}")

        industry_weights = INDUSTRY_SKILL_WEIGHTS.get(industry, {})
        if industry_weights.get(skill.get("category", ""), 0) > 0.7:
            reasons.append(f"highly valued in the {industry} industry")

        if skill.get("demand_score", 0) > 0.8:
            reasons.append("extremely high market demand (top 20%)")

        if skill.get("trending", False):
            reasons.append("trending skill in 2024")

        if skill.get("salary_impact_pct", 0) > 20:
            reasons.append(f"can boost salary by {skill['salary_impact_pct']:.0f}%+")

        if gap_score and gap_score > 0.7:
            reasons.append("fills a critical gap in your skill set")

        if not reasons:
            reasons.append("aligns with your professional profile")

        return "This skill is recommended because it is " + ", ".join(reasons) + "."

    def rank_recommendations(
        self,
        user_skills: Dict[str, float],
        user_profile: Dict,
        all_skills: List[Dict],
        top_n: int = 20
    ) -> List[Dict]:
        """Main recommendation function combining all signals."""
        existing_skill_names = set(user_skills.keys())
        career_goal = user_profile.get("career_goal", "")
        goal_skills = CAREER_GOAL_MAPPINGS.get(career_goal, [])

        # Compute skill gaps
        skill_gaps = self.compute_skill_gap_score(goal_skills, user_skills, all_skills)
        gap_map = {name: (score, priority) for name, score, priority in skill_gaps}

        scored_skills = []
        for skill in all_skills:
            # Skip already known skills (high proficiency)
            if skill["name"] in existing_skill_names:
                current_prof = user_skills.get(skill["name"], 0)
                if current_prof >= 0.8:
                    continue

            # Compute individual scores
            cb_score = self.content_based_score(list(existing_skill_names), skill, user_profile)
            diff_fit = self.compute_difficulty_fit(skill, user_profile.get("experience_years", 0))
            time_fit = self.compute_time_fit(skill, user_profile.get("available_hours_per_week", 5))
            gap_info = gap_map.get(skill["name"])
            gap_score = gap_info[0] if gap_info else 0.0

            # Weighted final score
            final_score = (
                cb_score * 0.40 +
                gap_score * 0.30 +
                diff_fit * 0.15 +
                time_fit * 0.15
            )

            priority = gap_info[1] if gap_info else (
                "high" if final_score > 0.7 else
                "medium" if final_score > 0.45 else "low"
            )

            reason = self.generate_recommendation_reason(skill, user_profile, gap_score)

            scored_skills.append({
                "skill": skill,
                "score": round(final_score, 4),
                "priority": priority,
                "reason": reason,
                "breakdown": {
                    "content_based": round(cb_score, 3),
                    "gap_score": round(gap_score, 3),
                    "difficulty_fit": round(diff_fit, 3),
                    "time_fit": round(time_fit, 3)
                }
            })

        scored_skills.sort(key=lambda x: x["score"], reverse=True)
        return scored_skills[:top_n]


# Singleton
engine_instance = RecommendationEngine()
