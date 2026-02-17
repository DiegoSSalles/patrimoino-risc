from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app import error, models

from .base_schema import MetaData
from .departamentos_schema import DepartamentoSimples

__all__ = [
    "CategoriaEnum",
    "ItemPatrimonio",
    "IdentificacaoPatrimonio",
    "FinanceiroPatrimonio",
    "ArquivosPatrimonio",
    "PostPatrimonio",
    "PatchPatrimonio",
    "GetPatrimonio",
    "ResponsePatrimonios",
]


class CategoriaEnum(str, Enum):
    """Enum de categorias de patrimônio (PRD seção 4.4)"""
    MOBILIARIO = "MOBILIARIO"
    EQUIPAMENTO = "EQUIPAMENTO"


class ItemPatrimonio(BaseModel):
    """Schema do item de patrimônio (PRD RN-PAT-001)

    Attributes:
        nome: Nome do bem (obrigatório)
        categoria: MOBILIARIO ou EQUIPAMENTO
        tipo: Tipo específico (Cadeira, Monitor, etc.)
        numero_serie: Número de série (obrigatório para EQUIPAMENTO)
        quantidade: Quantidade de itens (default 1)
        descricao: Descrição detalhada
    """

    nome: str = Field(..., min_length=2, max_length=255, description="Nome do bem")
    categoria: CategoriaEnum = Field(..., description="Categoria do patrimônio")
    tipo: str | None = Field(None, max_length=100, description="Tipo específico")
    numero_serie: str | None = Field(None, max_length=100, description="Número de série")
    quantidade: int = Field(default=1, ge=1, description="Quantidade de itens")
    descricao: str | None = Field(None, description="Descrição detalhada")

    @model_validator(mode="after")
    def validate_numero_serie_obrigatorio(self):
        """RN-PAT-001: numero_serie obrigatório para EQUIPAMENTO"""
        if self.categoria == CategoriaEnum.EQUIPAMENTO and not self.numero_serie:
            raise ValueError(
                "O campo 'numero_serie' é obrigatório para categoria EQUIPAMENTO."
            )
        return self


class IdentificacaoPatrimonio(BaseModel):
    """Schema de identificação/localização do patrimônio

    Attributes:
        departamento_id: FK para departamento (= unidade_id do PRD)
        responsavel_nome: Nome do responsável
        projeto: Projeto vinculado
    """

    departamento_id: UUID | None = Field(
        None, description="ID do departamento (unidade)"
    )
    responsavel_nome: str | None = Field(
        None, max_length=255, description="Nome do responsável"
    )
    projeto: str | None = Field(
        None, max_length=255, description="Projeto vinculado"
    )


class FinanceiroPatrimonio(BaseModel):
    """Schema financeiro do patrimônio (PRD RN-PAT-003, RN-PAT-005)

    Attributes:
        fornecedor: Nome do fornecedor
        data_aquisicao: Data de aquisição (ISO-8601)
        valor_unitario: Valor unitário (>= 0, 2 casas decimais)
    """

    fornecedor: str | None = Field(
        None, max_length=255, description="Nome do fornecedor"
    )
    data_aquisicao: date | None = Field(
        None, description="Data de aquisição (YYYY-MM-DD)"
    )
    valor_unitario: Decimal | None = Field(
        None, ge=0, decimal_places=2, description="Valor unitário em R$"
    )


class ArquivosPatrimonio(BaseModel):
    """Schema de arquivos do patrimônio

    Attributes:
        url_foto: Caminho/URL da foto
        url_nota_fiscal: Caminho/URL da nota fiscal
    """

    url_foto: str | None = Field(None, description="URL/caminho da foto")
    url_nota_fiscal: str | None = Field(None, description="URL/caminho da nota fiscal")


class PostPatrimonio(BaseModel):
    """Schema para criação de patrimônio (PRD seção 6.3)

    Composição dos 4 schemas: identificacao + item + financeiro + arquivos
    """

    identificacao: IdentificacaoPatrimonio = Field(
        default_factory=IdentificacaoPatrimonio,
        description="Dados de identificação/localização",
    )
    item: ItemPatrimonio = Field(..., description="Dados do item")
    financeiro: FinanceiroPatrimonio = Field(
        default_factory=FinanceiroPatrimonio,
        description="Dados financeiros",
    )
    arquivos: ArquivosPatrimonio = Field(
        default_factory=ArquivosPatrimonio,
        description="Arquivos vinculados",
    )

    def to_model_dict(self) -> dict:
        """Converte os schemas compostos em dict plano para o model."""
        data = {}
        # Item
        data["nome"] = self.item.nome
        data["categoria"] = self.item.categoria.value
        data["tipo"] = self.item.tipo
        data["numero_serie"] = self.item.numero_serie
        data["quantidade"] = self.item.quantidade
        data["descricao"] = self.item.descricao
        # Identificação
        data["departamento_id"] = self.identificacao.departamento_id
        data["responsavel_nome"] = self.identificacao.responsavel_nome
        data["projeto"] = self.identificacao.projeto
        # Financeiro
        data["fornecedor"] = self.financeiro.fornecedor
        data["data_aquisicao"] = self.financeiro.data_aquisicao
        data["valor_unitario"] = self.financeiro.valor_unitario
        # Arquivos
        data["url_foto"] = self.arquivos.url_foto
        data["url_nota_fiscal"] = self.arquivos.url_nota_fiscal
        return data


class PatchPatrimonio(BaseModel):
    """Schema para atualização parcial de patrimônio

    Todos os campos opcionais. Estrutura plana (sem composição).
    """

    nome: str | None = Field(None, min_length=2, max_length=255)
    categoria: CategoriaEnum | None = None
    tipo: str | None = Field(None, max_length=100)
    numero_serie: str | None = Field(None, max_length=100)
    quantidade: int | None = Field(None, ge=1)
    descricao: str | None = None
    departamento_id: UUID | None = None
    responsavel_nome: str | None = Field(None, max_length=255)
    projeto: str | None = Field(None, max_length=255)
    fornecedor: str | None = Field(None, max_length=255)
    data_aquisicao: date | None = None
    valor_unitario: Decimal | None = Field(None, ge=0, decimal_places=2)
    url_foto: str | None = None
    url_nota_fiscal: str | None = None


class GetPatrimonio(BaseModel):
    """Schema de resposta de patrimônio"""

    id: UUID = Field(..., description="ID do patrimônio")
    nome: str = Field(..., description="Nome do bem")
    categoria: str = Field(..., description="Categoria")
    tipo: str | None = Field(None, description="Tipo específico")
    codigo_patrimonio: str = Field(..., description="Código RISC-YYYY-XXXX")
    numero_serie: str | None = Field(None, description="Número de série")
    quantidade: int = Field(..., description="Quantidade")
    descricao: str | None = Field(None, description="Descrição")
    valor_unitario: Decimal | None = Field(None, description="Valor unitário")
    data_aquisicao: date | None = Field(None, description="Data de aquisição")
    fornecedor: str | None = Field(None, description="Fornecedor")
    responsavel_nome: str | None = Field(None, description="Responsável")
    projeto: str | None = Field(None, description="Projeto")
    departamento: DepartamentoSimples | None = Field(None, description="Departamento")
    url_foto: str | None = Field(None, description="URL da foto")
    url_nota_fiscal: str | None = Field(None, description="URL da nota fiscal")
    created_at: datetime = Field(..., description="Data de criação")
    updated_at: datetime | None = Field(None, description="Última atualização")

    class Config:
        from_attributes = True


class ResponsePatrimonios(BaseModel):
    """Schema de resposta paginada para listagem de patrimônios"""

    meta: MetaData
    data: list[GetPatrimonio]

    class Config:
        from_attributes = True
