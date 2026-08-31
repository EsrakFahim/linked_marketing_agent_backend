from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import UserRole
from app.db.base import Base

if TYPE_CHECKING:
      from app.models.refresh_session import RefreshSession


class User(Base):
      __tablename__ = "users"

      id: Mapped[int] = mapped_column(
            primary_key=True,
              index=True
            )

      userName: Mapped[str] = mapped_column(
            String(50),
            unique=True,
            nullable=False
          )
      email: Mapped[str] = mapped_column(
            String(100),
            unique=True,
            nullable=False
          )
      password: Mapped[str] = mapped_column(
            String(255),
            nullable=False
          )
      role: Mapped[UserRole] = mapped_column(
            String(20),
            nullable=False,
            default=UserRole.USER
          )
      name: Mapped[str] = mapped_column(
            String(100),
            nullable=False
          )

      refresh_sessions: Mapped[list["RefreshSession"]] = relationship(
            back_populates="user",
            cascade="all, delete-orphan"
          )