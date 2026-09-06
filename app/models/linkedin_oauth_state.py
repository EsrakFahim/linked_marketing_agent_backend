from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class LinkedinOAuthState(Base):
      __tablename__ = "linkedin_oauth_states"

      id: Mapped[int] = mapped_column(
            primary_key=True,
            index=True,
            unique=True
      )
      user_id: Mapped[int] = mapped_column(
            ForeignKey("users.id", ondelete="CASCADE"),
            index=True,
            nullable=False
        )

      state: Mapped[str] = mapped_column(
            String(255),
            index=True,
            nullable=False,
            unique=True
        )

      expires_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=False
        )

      used_at: Mapped[datetime | None] = mapped_column(
            DateTime(timezone=True),
            nullable=True
        )

      created_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            default=lambda: datetime.now(timezone.utc),
            nullable=False
        )