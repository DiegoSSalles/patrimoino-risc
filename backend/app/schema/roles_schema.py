from uuid import UUID

from fastapi import Form
from pydantic import BaseModel, Field, model_validator

from app import error, models

from .base_schema import MetaData
from .types_annotated import *

__all__ = [
    "PostRoles",
    "GetRoles",
    "PatchRoles",
    "ResponseRoles",
]


class PostRoles(BaseModel):
    """__summary__

    Attributes:
        name (str): descrever name.
        access_level (int): descrever access_level.
        description (str): descrever description.
    """

    name: str = Field(..., description="name Documentar")
    access_level: int = Field(..., description="access_level Documentar")
    description: str | None = Field(None, description="description Documentar")

    @model_validator(mode="before")
    @classmethod
    def validators_roles(self, data) -> "PostRoles":
        try:
            if "name" not in data:
                raise error.CustomException(
                    422,
                    "É necessário informar o name para prosseguir.",
                )
            if models.Roles.get("name", data["name"]):
                raise error.CustomException(
                    422,
                    f"'{data['name']}' já está cadastrado.",
                )
            ...
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)

    @classmethod
    def as_form(
        cls,
        name: str = Form(..., description="name Documentar"),
        access_level: int = Form(..., description="access_level Documentar"),
        description: str | None = Form(
            None, description="description Documentar"
        ),
    ):
        return cls(
            name=name,
            access_level=access_level,
            description=description,
        )


class GetRoles(BaseModel):
    """__summary__

    Attributes:
        name (str): descrever name.
        access_level (int): descrever access_level.
        description (str): descrever description.
        uuid (UUID): descrever uuid.
        created_at (datetime): descrever created_at.
        updated_at (datetime): descrever updated_at.
    """

    name: str = Field(..., description="name Documentar")
    access_level: int = Field(..., description="access_level Documentar")
    description: str | None = Field(None, description="description Documentar")
    id: UUID = Field(..., description="uuid Documentar")

    class Config:
        from_attributes = True


class PatchRoles(BaseModel):
    """__summary__

    Attributes:
        name (str): descrever name.
        access_level (int): descrever access_level.
        description (str): descrever description.
    """

    name: str = Field(None, description="name Documentar")
    access_level: int = Field(None, description="access_level Documentar")
    description: str | None = Field(None, description="description Documentar")


class ResponseRoles(BaseModel):
    meta: MetaData
    data: list[GetRoles]

    class Config:
        from_attributes = True
