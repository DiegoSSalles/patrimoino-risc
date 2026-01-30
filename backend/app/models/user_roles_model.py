from __future__ import annotations

from uuid import UUID

from typing import TYPE_CHECKING
from sqlalchemy.dialects.postgresql import UUID as SQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey

from app.db.base_class import Base

if TYPE_CHECKING:
    from .roles_model import Roles
    from .users_model import Users


class UserRoles(Base):
    """Modelo da tabela de Role

    Attributes:
        user_id (UUID): uuid do usuario.
        role_id(UUID): uuid do papel.
    """

    user_id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True), ForeignKey("users.id")
    )
    role_id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True), ForeignKey("roles.id")
    )

    user: Mapped["Users"] = relationship("Users", back_populates="user_roles")
    role: Mapped["Roles"] = relationship(
        "Roles", back_populates="user_roles", lazy="joined"
    )

