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
