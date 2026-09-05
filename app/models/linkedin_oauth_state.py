from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class LinkedinOAuthState(Base):
      __tablename__ = "linkedin_oauth_states"

      id: Mapped[int] = mapped_column(
            primary_key=True,
            index=True,
            unique=True
      )
      user_id: Mapped[str] = mapped_column(
            ForeignKey("users.id", ondelete="CASCADE"),
            index=True,
            nullable=False
        )

      state: Mapped[str] = mapped_column(
            String(255),
            index=True,
            nullable=False
        )

      expires_at: Mapped[datetime] = mapped_column(
            DateTime,
            nullable=False
        )

      use_at: Mapped[datetime] = mapped_column(
            DateTime,
            nullable=True
        )

      created_at: Mapped[datetime] = mapped_column(
            DateTime,
            default=datetime.utcnow,
            nullable=False
        )