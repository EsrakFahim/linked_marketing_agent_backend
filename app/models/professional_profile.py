
from sqlalchemy import JSON, Column, ForeignKey, Integer, String, Text

from app.db.base import Base


class ProfessionalProfile(Base):
    __tablename__ = "professional_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    headline = Column(Text, nullable=True)
    about = Column(Text, nullable=True)
    profession = Column(String(255), nullable=True)
    skills = Column(JSON, default=list)
    experience = Column(JSON, default=list)
    target_audience = Column(Text, nullable=True)
    marketing_goals = Column(JSON, default=list)
