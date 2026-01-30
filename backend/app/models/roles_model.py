from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from .user_roles_model import UserRoles


class Roles(Base):
    """Modelo da tabela de Role

    Attributes:
        name (str): nome do papel.
        access_level(int): nivel de permição do papel.
    """

    name: Mapped[str] = mapped_column(String(45), nullable=False, unique=True)
    access_level: Mapped[int] = mapped_column(Integer(), nullable=False)
    description: Mapped[str | None] = mapped_column(String(250))

    user_roles: Mapped[list["UserRoles"]] = relationship(
        "UserRoles", back_populates="role"
    )
