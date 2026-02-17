from uuid import UUID

from fastapi import Form
from pydantic import BaseModel, Field, model_validator

from app import error, models, util

from .base_schema import MetaData
from .types_annotated import Cpf, Email, Password, FullName

__all__ = [
    "PostUsers",
    "GetUsers",
    "PatchUsers",
    "ResponseUsers",
    # Multi-Step Schemas
    "Etapa1InformacoesPessoais",
    "Etapa2Credenciais",
    "PostUsuarioMultiStep",
    "GetUsuarioCompleto",
]


class PostUsers(BaseModel):
    """Modelo para criação de usuários.

    Attributes:
        username (Username): Nome de usuário.
        email (Email): Email do usuário.
        password (Password): Senha do usuário.
        active (bool): Indica se o usuário está ativo.
        full_name (str | None): Nome completo do usuário.
        cpf (str): CPF do usuário.
    """

    # username: str = Field(..., description="Nome de usuário")
    email: str = Field(..., description="Email do usuário")
    password: bytes = Field(..., description="Senha do usuário")
    active: bool | None = Field(
        None, description="Indica se o usuário está ativo"
    )
    full_name: str | None = Field(None, description="Nome completo do usuário")
    cpf: Cpf = Field(..., description="CPF do usuário")

    @model_validator(mode="before")
    @classmethod
    def validators_user(self, data) -> "PostUsers":
        try:
            data["email"] = util.normalize_email(data["email"])

            if models.Users.get("email", data["email"]):
                raise error.CustomException(
                    422,
                    f"'{data['email']}' já está cadastrado.",
                )
            if "full_name" in data:
                data["full_name"] = util.normalize_capitalize(
                    data["full_name"]
                )

            data["password"] = util.normalize_password(data["password"])

            data["cpf"] = util.validate_cpf(data["cpf"])

            if models.Users.get("cpf", data["cpf"]):
                raise error.CustomException(
                    422,
                    f"'{data['cpf']}' já está cadastrado.",
                )

            return data
        except Exception as e:
            raise error.custom_HTTPException(e)

    @classmethod
    def as_form(
        cls,
        # username: str = Form(..., description="Nome de usuário"),
        email: Email = Form(..., description="Email do usuário"),
        password: Password = Form(..., description="Senha do usuário"),
        active: bool = Form(
            None, description="Indica se o usuário está ativo"
        ),
        full_name: FullName = Form(
            None, description="Nome completo do usuário"
        ),
        cpf: Cpf = Form(..., description="CPF do usuário"),
    ):
        return cls(
            # username=username,
            email=email,
            password=password,
            active=active,
            full_name=full_name,
            cpf=cpf,
        )


class GetUsers(BaseModel):
    """Modelo para visualização de usuários.

    Attributes:
        username (str): Nome de usuário.
        email (str): Email do usuário.
        active (bool): Indica se o usuário está ativo.
        uuid (UUID): UUID do usuário.
        created_at (datetime): Data de criação do usuário.
        updated_at (datetime): Data de última atualização do usuário.
        full_name (str | None): Nome completo do usuário.
        cpf (str): CPF do usuário.
    """

    # username: str = Field(..., description="Nome de usuário")
    email: str = Field(..., description="Email do usuário")
    active: bool = Field(..., description="Indica se o usuário está ativo")
    id: UUID = Field(..., description="UUID do usuário")
    full_name: FullName | None = Field(
        None, description="Nome completo do usuário"
    )
    cpf: str = Field(..., description="CPF do usuário")

    class Config:
        from_attributes = True


class PatchUsers(BaseModel):
    """Modelo para atualização de usuários.

    Attributes:
        username (str | None): Nome de usuário.
        email (str | None): Email do usuário.
        password (str | None): Senha do usuário.
        active (bool | None): Indica se o usuário está ativo.
        full_name (str | None): Nome completo do usuário.
        cpf (str | None): CPF do usuário.
    """

    # username: str = Field(None, description="Nome de usuário")
    email: str = Field(None, description="Email do usuário")
    password: bytes = Field(None, description="Senha do usuário")
    active: bool | None = Field(
        None, description="Indica se o usuário está ativo"
    )
    full_name: str | None = Field(None, description="Nome completo do usuário")
    cpf: str | None = Field(None, description="CPF do usuário")

    @model_validator(mode="before")
    @classmethod
    def validators_user(self, data) -> "PostUsers":
        try:
            # if "username" in data:
            #     data["username"] = util.normalize_lower(data["username"])
            if "email" in data:
                data["email"] = util.normalize_email(data["email"])
            if "password" in data:
                data["password"] = util.normalize_password(data["password"])
            if "full_name" in data:
                data["full_name"] = util.normalize_capitalize(
                    data["full_name"]
                )
            if "cpf" in data:
                data["cpf"] = util.validate_cpf(data["cpf"])

            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class ResponseUsers(BaseModel):
    """Modelo para a resposta com a lista de usuários.

    Attributes:
        meta (MetaData): Metadados da resposta.
        data (list[GetUsers]): Lista de usuários.
    """

    meta: MetaData
    data: list[GetUsers]

    class Config:
        from_attributes = True


# ============================================
# SCHEMAS MULTI-STEP PARA CADASTRO DE USUÁRIO
# ============================================

class Etapa1InformacoesPessoais(BaseModel):
    """Etapa 1 do Wizard: Informações Pessoais
    
    Campos obrigatórios para a primeira etapa do cadastro.
    
    Attributes:
        full_name (str): Nome completo do usuário
        email (str): Email do usuário (único)
        cpf (str): CPF do usuário (único, 11 dígitos)
        departamento_id (UUID): ID do departamento vinculado
    """
    
    full_name: str = Field(
        ..., 
        min_length=3,
        max_length=100,
        description="Nome completo do usuário"
    )
    email: Email = Field(
        ..., 
        description="Email do usuário"
    )
    cpf: Cpf = Field(
        ..., 
        description="CPF do usuário (11 dígitos)"
    )
    departamento_id: UUID = Field(
        ..., 
        description="ID do departamento vinculado"
    )
    
    @model_validator(mode="before")
    @classmethod
    def validate_etapa1(cls, data) -> "Etapa1InformacoesPessoais":
        """Validações da Etapa 1"""
        try:
            # Normalizar e validar email
            if "email" in data:
                data["email"] = util.normalize_email(data["email"])
                if models.Users.get("email", data["email"]):
                    raise error.CustomException(
                        409,
                        f"Email '{data['email']}' já está cadastrado."
                    )
            
            # Normalizar nome
            if "full_name" in data:
                data["full_name"] = util.normalize_capitalize(data["full_name"])
            
            # Validar CPF
            if "cpf" in data:
                data["cpf"] = util.validate_cpf(data["cpf"])
                if models.Users.get("cpf", data["cpf"]):
                    raise error.CustomException(
                        409,
                        f"CPF '{data['cpf']}' já está cadastrado."
                    )
            
            # Validar departamento existe
            if "departamento_id" in data:
                dept = models.Departamentos.get("id", data["departamento_id"])
                if not dept:
                    raise error.CustomException(
                        404,
                        "Departamento não encontrado."
                    )
                if not dept.ativo:
                    raise error.CustomException(
                        422,
                        "Departamento está inativo."
                    )
            
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class Etapa2Credenciais(BaseModel):
    """Etapa 2 do Wizard: Credenciais e Permissões
    
    Campos para a segunda etapa do cadastro.
    
    Attributes:
        password (str): Senha do usuário
        password_confirm (str): Confirmação da senha
        active (bool): Status ativo/inativo
        role_ids (list[UUID]): IDs das roles/permissões
    """
    
    password: str = Field(
        ..., 
        min_length=6,
        description="Senha do usuário (mínimo 6 caracteres)"
    )
    password_confirm: str = Field(
        ..., 
        description="Confirmação da senha"
    )
    active: bool = Field(
        True, 
        description="Status ativo/inativo do usuário"
    )
    role_ids: list[UUID] | None = Field(
        None, 
        description="IDs das roles/permissões do usuário"
    )
    
    @model_validator(mode="before")
    @classmethod
    def validate_etapa2(cls, data) -> "Etapa2Credenciais":
        """Validações da Etapa 2"""
        try:
            # Validar se senhas conferem
            if data.get("password") != data.get("password_confirm"):
                raise error.CustomException(
                    422,
                    "As senhas não conferem."
                )
            
            # Validar roles existem
            if "role_ids" in data and data["role_ids"]:
                for role_id in data["role_ids"]:
                    role = models.Roles.get("id", role_id)
                    if not role:
                        raise error.CustomException(
                            404,
                            f"Role '{role_id}' não encontrada."
                        )
            
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class PostUsuarioMultiStep(BaseModel):
    """Schema combinado para criação de usuário via Multi-Step
    
    Une os dados das duas etapas para criar o usuário completo.
    """
    
    # Etapa 1 - Informações Pessoais
    full_name: str = Field(..., min_length=3, max_length=100)
    email: Email = Field(...)
    cpf: Cpf = Field(...)
    departamento_id: UUID = Field(...)
    
    # Etapa 2 - Credenciais
    password: bytes = Field(..., min_length=6)
    active: bool = Field(True)
    role_ids: list[UUID] | None = Field(None)
    
    @model_validator(mode="before")
    @classmethod
    def validate_usuario_completo(cls, data) -> "PostUsuarioMultiStep":
        """Validação completa do usuário"""
        try:
            # Normalizar email
            if "email" in data:
                data["email"] = util.normalize_email(data["email"])
                if models.Users.get("email", data["email"]):
                    raise error.CustomException(409, "Email já cadastrado.")
            
            # Normalizar nome
            if "full_name" in data:
                data["full_name"] = util.normalize_capitalize(data["full_name"])
            
            # Validar e normalizar CPF
            if "cpf" in data:
                data["cpf"] = util.validate_cpf(data["cpf"])
                if models.Users.get("cpf", data["cpf"]):
                    raise error.CustomException(409, "CPF já cadastrado.")
            
            # Validar departamento
            if "departamento_id" in data:
                dept = models.Departamentos.get("id", data["departamento_id"])
                if not dept:
                    raise error.CustomException(404, "Departamento não encontrado.")
            
            # Hash da senha
            if "password" in data:
                data["password"] = util.normalize_password(data["password"])
            
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class GetUsuarioCompleto(BaseModel):
    """Schema de retorno com dados completos do usuário, incluindo departamento"""
    
    id: UUID = Field(..., description="ID do usuário")
    full_name: str | None = Field(None, description="Nome completo")
    email: str = Field(..., description="Email")
    cpf: str = Field(..., description="CPF")
    active: bool = Field(..., description="Status ativo/inativo")
    departamento_id: UUID | None = Field(None, description="ID do departamento")
    departamento_nome: str | None = Field(None, description="Nome do departamento")
    
    class Config:
        from_attributes = True
