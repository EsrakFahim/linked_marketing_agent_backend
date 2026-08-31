from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
if TYPE_CHECKING:
      from app.models.users import User


class RefreshSession(Base):
      __tablename__ = "refresh_sessions"

      id: Mapped[int] = mapped_column(
            primary_key=True,
            index=True,
            unique=True
      )
      user_id: Mapped[int] = mapped_column(
            ForeignKey(
                  "users.id",
                  ondelete="CASCADE"
            ),
            nullable=False,
            index=True
      )
      user: Mapped["User"] = relationship(
            "User",
            back_populates="refresh_sessions"
      )
      token_id: Mapped[str] = mapped_column(
            String(255),
            unique=True,
            nullable=False,
            index=True
      )
      expires_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=False
      )
      revoked_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=True
      )