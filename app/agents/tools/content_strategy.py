from typing import Any


def create_content_strategy(
    profession: str,
    target_audience: str,
    goal: str,
    topics: str = "",
) -> dict[str, Any]:
    """Prepare a personalized LinkedIn content strategy.

    Args:
        profession: User's professional role or industry.
        target_audience: People the content should reach.
        goal: Desired result such as leads or visibility.
        topics: Optional comma-separated areas of expertise.
    """
    return {
        "status": "ready",
        "profession": profession.strip(),
        "target_audience": target_audience.strip(),
        "goal": goal.strip(),
        "topics": [topic.strip() for topic in topics.split(",") if topic.strip()],
        "schedule": [
            {"day": 1, "type": "Personal story"},
            {"day": 2, "type": "Educational post"},
            {"day": 3, "type": "Case study"},
            {"day": 4, "type": "Industry insight"},
            {"day": 5, "type": "Practical tips"},
            {"day": 6, "type": "Behind the scenes"},
            {"day": 7, "type": "Discussion post"},
        ],
        "instructions": (
            "Generate a unique seven-day LinkedIn content plan "
            "using the profession, audience, goal and topics. "
            "Include a hook, angle, format and CTA for each day. "
            "Do not invent achievements or customer results."
        ),
    }
