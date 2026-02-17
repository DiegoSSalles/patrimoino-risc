from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, Numeric, Date, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from .departamentos_model import Departamentos


class Patrimonios(Base):
    """Modelo da tabela de Patrimônios (PRD v1.0, seção 4.4)

    Attributes:
        nome (str): Nome do bem
        categoria (str): MOBILIARIO ou EQUIPAMENTO
        tipo (str): Tipo específico (Cadeira, Monitor, etc.)
        codigo_patrimonio (str): Código etiqueta RISC-YYYY-XXXX (único)
        numero_serie (str): Número de série (obrigatório para EQUIPAMENTO)
        quantidade (int): Quantidade de itens (default 1)
        descricao (str): Descrição detalhada
        valor_unitario (Decimal): Valor de aquisição
        data_aquisicao (date): Data de aquisição
        fornecedor (str): Nome do fornecedor
        responsavel_nome (str): Nome do responsável
        projeto (str): Projeto vinculado
        departamento_id (UUID): FK para departamentos (= unidade_id do PRD)
        url_foto (str): Caminho da foto
        url_nota_fiscal (str): Caminho da nota fiscal
    """

    nome: Mapped[str] = mapped_column(String(255), nullable=False)
    categoria: Mapped[str] = mapped_column(String(20), nullable=False)
    tipo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    codigo_patrimonio: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    numero_serie: Mapped[str | None] = mapped_column(String(100), nullable=True)
    quantidade: Mapped[int] = mapped_column(Integer, default=1)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    valor_unitario: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    data_aquisicao: Mapped[str | None] = mapped_column(Date, nullable=True)
    fornecedor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    responsavel_nome: Mapped[str | None] = mapped_column(String(255), nullable=True)
    projeto: Mapped[str | None] = mapped_column(String(255), nullable=True)
    departamento_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departamentos.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    url_foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    url_nota_fiscal: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationship
    departamento: Mapped["Departamentos | None"] = relationship(
        "Departamentos", lazy="selectin"
    )
