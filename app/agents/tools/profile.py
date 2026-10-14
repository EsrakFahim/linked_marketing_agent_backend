from typing import Any


def analyze_linkedin_profile(
    headline: str = "",
    about: str = "",
    target_audience: str = "",
    skills: str = "",
) -> dict[str, Any]:
    """Evaluate available LinkedIn profile details.

    All inputs are optional. Never invent missing fields.

    Args:
        headline: LinkedIn headline, if provided.
        about: LinkedIn About section, if provided.
        target_audience: Intended clients, recruiters or employers.
        skills: Comma-separated professional skills, if provided.
    """
    headline = (headline or "").strip()
    about = (about or "").strip()
    audience = (target_audience or "").strip()
    skill_list = [item.strip() for item in (skills or "").split(",") if item.strip()]

    recommendations = []
    missing = []

    if not headline:
        missing.append("headline")
        recommendations.append(
            "Add a headline stating your role, specialization "
            "and value to your target audience."
        )
    elif len(headline) < 40:
        recommendations.append("Consider a more descriptive, keyword-rich headline.")

    if not about:
        missing.append("about")
        recommendations.append(
            "Write an About section explaining your expertise, "
            "proof of work and a clear call to action."
        )

    if not audience:
        missing.append("target_audience")
        recommendations.append(
            "Define whether your priority is clients, "
            "recruiters or industry connections."
        )

    if not skill_list:
        missing.append("skills")
        recommendations.append("Highlight skills relevant to your target audience.")

    return {
        "status": ("partial_analysis" if missing else "complete_input"),
        "available_data": {
            "headline": headline or None,
            "about": about or None,
            "target_audience": audience or None,
            "skills": skill_list,
        },
        "missing_fields": missing,
        "recommendations": recommendations,
        "note": (
            "Missing fields were not retrieved or verified. "
            "Recommendations about them are general guidance, "
            "not findings about the actual LinkedIn profile."
        ),
    }
