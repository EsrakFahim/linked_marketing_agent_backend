
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ProfessionalProfile(Base):
    __tablename__ = "professional_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )

    headline: Mapped[str | None] = mapped_column(String(255), nullable=True)

    about: Mapped[str | None] = mapped_column(Text, nullable=True)

    profession: Mapped[str | None] = mapped_column(String(255), nullable=True)

    skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    experience: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    target_audience: Mapped[str | None] = mapped_column(Text, nullable=True)

    marketing_goals: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
