from uuid import UUID

from fastapi import Form
from pydantic import BaseModel, Field, model_validator

from app import error, models

from .base_schema import MetaData

# from .roles_schema import GetRoles


__all__ = [
    "PostUserRoles",
    "GetUserRoles",
    "PatchUserRoles",
    "ResponseUserRoles",
]


class PostUserRoles(BaseModel):
    """__summary__

    Attributes:
        user_id (UUID): descrever user_id.
        role_id (UUID): descrever role_id.
    """

    user_id: UUID = Field(..., description="user_id Documentar")
    role_id: UUID = Field(..., description="role_id Documentar")

    @model_validator(mode="before")
    @classmethod
    def validators_user_roles(self, data) -> "PostUserRoles":
        try:
            if not models.Users.get("id", data["user_id"]):
                raise error.CustomException(
                    422, "UUID do usuario não encontrado."
                )
            if not models.Roles.get("id", data["role_id"]):
                raise error.CustomException(
                    422, "UUID do papel não encontrado."
                )
            return data
        except Exception as e:
            raise error.custom_HTTPException(e)

    @classmethod
    def as_form(
        cls,
        user_id: UUID = Form(..., description="user_id Documentar"),
        role_id: UUID = Form(..., description="role_id Documentar"),
    ):
        return cls(
            user_id=user_id,
            role_id=role_id,
        )


class GetUserRoles(BaseModel):
    """__summary__

    Attributes:
        user_id (UUID): descrever user_id.
        role_id (UUID): descrever role_id.
        uuid (UUID): descrever uuid.
        created_at (datetime): descrever created_at.
        updated_at (datetime): descrever updated_at.
    """

    user_id: UUID = Field(..., description="user_id Documentar")
    role_id: UUID = Field(..., description="role_id Documentar")
    id: UUID = Field(..., description="uuid Documentar")

    #    role: list[GetRoles | None]

    class Config:
        from_attributes = True


class PatchUserRoles(BaseModel):
    """__summary__

    Attributes:
        user_id (UUID): descrever user_id.
        role_id (UUID): descrever role_id.
    """

    user_id: UUID = Field(None, description="user_id Documentar")
    role_id: UUID = Field(None, description="role_id Documentar")


class ResponseUserRoles(BaseModel):
    meta: MetaData
    data: list[GetUserRoles]

    class Config:
        from_attributes = True
