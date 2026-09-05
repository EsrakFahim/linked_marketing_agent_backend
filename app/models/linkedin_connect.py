from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class LinkedInConnection(Base):
    __tablename__ = "linkedin_connections"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
      )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
      )

    linkedin_member_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
      )

    access_token: Mapped[str] = mapped_column(
        Text,
        nullable=False
      )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
      )

    scopes: Mapped[str] = mapped_column(
        String(255),
        nullable=False
      )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow 
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
      )
