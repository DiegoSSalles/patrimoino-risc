import json
from typing import Annotated

from fastapi import APIRouter, Depends, Header
from fastapi.security import OAuth2PasswordRequestForm

from app import auth, core, error, models, schema, util

router = APIRouter(tags=["login"])


@router.get("/popDB/")
def populate_db():
    from app.db.init_db import pop_db

    pop_db()
    return "Ok"


@router.post("/login/access-token", response_model=schema.LoginResponse)
def post_login(login: Annotated[OAuth2PasswordRequestForm, Depends()]):
    """Logar"""
    try:
        user = models.Users.login("email", login.username, login.password)
        key = [key.role.access_level for key in user.user_roles]
        sub = {
            "user_id": str(user.id),
            "key": [i for i in range(1, 10 + 1)] if 10 in key else key,
        }
        token = auth.encode_token(
            json.dumps(sub),
            core.settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )
        response = schema.LoginResponse(
            access_token=token, token_type="Bearer", user=user
        )
        return response
    except Exception as e:
        raise error.custom_HTTPException(e)


@router.post(
    "/forgot-my-password/", response_model=schema.ForgotPasswordResponse
)
async def forgot_my_password(email: schema.ForgotPassword):
    """Esqueci minha senha"""
    try:
        user = models.Users.get("email", email.email)
        if not user:
            raise error.CustomException(404, "Email nao encontrado")
        code = util.generate_code()
        util.send_email(
            email.email,
            core.settings.PROJECT_NAME,
            util.template_string(
                "reset_password.html",
                {
                    "code": code,
                },
            ),
        )
        hash_to_string = core.get_password_hash(code).decode("utf-8")

        sub = {"code": hash_to_string, "user_id": str(user.id)}
        response = schema.ForgotPasswordResponse(
            token=auth.encode_token(
                json.dumps(sub),
                core.settings.RESET_PASSWORD_TOKEN_EXPIRATION_MINUTES,
            )
        )
        return response
    except Exception as e:
        raise error.custom_HTTPException(e)


@router.post("/forgot-my-password/code")
async def forgot_my_password_code(
    code: str,
    Authentication: str = Header(...),
):
    """Compara o codigo enviado para o email"""
    code = util.normalize_uper(code)

    print(Authentication)

    token_content = auth.decode_token(Authentication)
    if not core.verify_password(code, token_content["code"]):
        raise error.CustomException(401, "Código inválido")
    sub = {"status": "approved", "user_id": token_content["user_id"]}
    response = schema.ForgotPasswordResponse(
        token=auth.encode_token(
            json.dumps(sub),
            core.settings.RESET_PASSWORD_TOKEN_EXPIRATION_MINUTES,
        )
    )
    return response


@router.put("/new-password/")
def put_password(
    password: schema.ChangePassword, Authentication: str = Header(...)
):
    """Altera a senha do usuario"""
    sub = auth.decode_token(Authentication)
    models.Users.update(
        sub["user_id"],
        **password.model_dump(
            exclude_unset=True,
        ),
    )
    return "Senha alterada"
