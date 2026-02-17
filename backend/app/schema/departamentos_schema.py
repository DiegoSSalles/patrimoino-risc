from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app import error, models

from .base_schema import MetaData

__all__ = [
    "PostDepartamento",
    "GetDepartamento",
    "PatchDepartamento",
    "ResponseDepartamentos",
    "DepartamentoSimples",
]


class PostDepartamento(BaseModel):
    """Schema para criação de departamento

    Attributes:
        nome (str): Nome do departamento (obrigatório, único)
        descricao (str): Descrição do departamento (opcional)
        ativo (bool): Status ativo/inativo (default: True)
    """

    nome: str = Field(
        ..., 
        min_length=2, 
        max_length=100, 
        description="Nome do departamento"
    )
    descricao: str | None = Field(
        None, 
        description="Descrição do departamento"
    )
    ativo: bool = Field(
        True, 
        description="Status ativo/inativo"
    )

    @model_validator(mode="before")
    @classmethod
    def validate_nome_unico(cls, data) -> "PostDepartamento":
        """RN-DEPT-001: Unicidade de Nome (case-insensitive)"""
        try:
            if "nome" not in data:
                raise error.CustomException(
                    422,
                    "É necessário informar o nome do departamento.",
                )
            
            # Verificar se já existe departamento com mesmo nome
            existing = models.Departamentos.get("nome", data["nome"])
            if existing:
                raise error.CustomException(
                    409,
                    f"Departamento '{data['nome']}' já existe.",
                )
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class GetDepartamento(BaseModel):
    """Schema para retorno de departamento

    Attributes:
        id (UUID): ID do departamento
        nome (str): Nome do departamento
        descricao (str): Descrição do departamento
        ativo (bool): Status ativo/inativo
        created_at (datetime): Data de criação
        updated_at (datetime): Última atualização
    """

    id: UUID = Field(..., description="ID do departamento")
    nome: str = Field(..., description="Nome do departamento")
    descricao: str | None = Field(None, description="Descrição")
    ativo: bool = Field(..., description="Status ativo/inativo")
    created_at: datetime = Field(..., description="Data de criação")
    updated_at: datetime | None = Field(None, description="Última atualização")

    class Config:
        from_attributes = True


class DepartamentoSimples(BaseModel):
    """Schema simplificado para uso em relacionamentos (ex: dropdown)"""
    
    id: UUID = Field(..., description="ID do departamento")
    nome: str = Field(..., description="Nome do departamento")

    class Config:
        from_attributes = True


class PatchDepartamento(BaseModel):
    """Schema para atualização parcial de departamento

    Attributes:
        nome (str): Nome do departamento (opcional)
        descricao (str): Descrição do departamento (opcional)
        ativo (bool): Status ativo/inativo (opcional)
    """

    nome: str | None = Field(
        None, 
        min_length=2, 
        max_length=100, 
        description="Nome do departamento"
    )
    descricao: str | None = Field(
        None, 
        description="Descrição do departamento"
    )
    ativo: bool | None = Field(
        None, 
        description="Status ativo/inativo"
    )


class ResponseDepartamentos(BaseModel):
    """Schema de resposta paginada para listagem de departamentos"""
    
    meta: MetaData
    data: list[GetDepartamento]

    class Config:
        from_attributes = True
