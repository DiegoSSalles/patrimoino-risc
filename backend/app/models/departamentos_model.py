from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from .users_model import Users


class Departamentos(Base):
    """Modelo da tabela de Departamentos

    Attributes:
        nome (str): Nome do departamento (único)
        descricao (str): Descrição do departamento (opcional)
        ativo (bool): Status ativo/inativo do departamento
    """

    nome: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationship com usuários
    usuarios: Mapped[list["Users"]] = relationship(
        "Users", back_populates="departamento", lazy="selectin"
    )
