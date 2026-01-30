from fastapi import Form
from pydantic import BaseModel, Field, model_validator

from app import error

from .types_annotated import Email, Password
from .users_schema import GetUsers

__all__ = [
    "Login",
    "LoginResponse",
    "ForgotPassword",
    "ForgotPasswordResponse",
    "ChangePassword",
]


class Login(BaseModel):
    """Schema utilizado no Login

    Attributes:
        email (str): email do Usuario.
        password(str): Senha.
    """

    username: str = Field(..., description="email Documentar")
    password: str = Field(..., description="password Documentar")

    @classmethod
    def as_form(
        cls,
        username: Email = Form(..., description="email Documentar"),
        password: str = Form(..., description="password Documentar"),
    ):
        return cls(
            username=username,
            password=password,
        )

    @model_validator(mode="before")
    @classmethod
    def validators_user(self, data):
        try:
            data["username"] = data["username"].lower()

            return data
        except Exception as e:
            raise error.custom_HTTPException(e)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: GetUsers

    class Config:
        from_attributes = True


class ForgotPassword(BaseModel):
    email: str


class ForgotPasswordResponse(BaseModel):
    token: str

    class Config:
        from_attributes = True


class ChangePassword(BaseModel):
    password: Password = Form(description="Senha", min_length=6)
