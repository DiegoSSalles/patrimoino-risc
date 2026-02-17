from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Boolean, LargeBinary, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship


from app.db.base_class import Base

if TYPE_CHECKING:
    from .roles_model import UserRoles
    from .departamentos_model import Departamentos


class Users(Base):
    """Modelo da tabela de User

    Attributes:

        email (str): descrever username.
        password (bytes): descrever password.
        active (bool): descrever active.
        role_id (UUID): descrever role_id.
        departamento_id (UUID): ID do departamento vinculado.
    """

    email: Mapped[str] = mapped_column(String(100), unique=True)
    full_name: Mapped[str] = mapped_column(String(), nullable=True)
    cpf: Mapped[str] = mapped_column(String(11), unique=True)
    password: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Foreign Key para Departamento
    departamento_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("departamentos.id", ondelete="SET NULL"), 
        nullable=True
    )

    # Relationships
    user_roles: Mapped[list["UserRoles"]] = relationship(
        "UserRoles", back_populates="user", lazy="joined"
    )
    
    departamento: Mapped["Departamentos | None"] = relationship(
        "Departamentos", back_populates="usuarios", lazy="joined"
    )
