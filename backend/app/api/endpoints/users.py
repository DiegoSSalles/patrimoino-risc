# app/routers/users.py

from fastapi import APIRouter, Response, status
from fastapi.param_functions import Depends
from pydantic.types import UUID4

from app import auth, error, schema
from app.util import QueryParametersDep
from app.db.session import _db
from ..services.users_service import UsersService


router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/",
    response_model=schema.ResponseUsers,
    status_code=status.HTTP_200_OK,
)
def get_users(
    query_parameters: QueryParametersDep,
    Authentication: str = Depends(auth.Key.n1),
) -> schema.ResponseUsers:
    """Realiza requisiçoes tipo **GET** em **Users** models"""
    try:
        return UsersService.get_users(query_parameters)
    except Exception as e:
        error.custom_HTTPException(e)


@router.post(
    "/",
    response_model=schema.GetUsers,
    status_code=status.HTTP_201_CREATED,
)
def create_users(
    json_data: schema.PostUsers,
    session: _db,  # <-- Dependência da sessão adicionada
    Authentication: str = Depends(auth.Key.n0),
) -> schema.GetUsers:
    """Recebe uma requisição tipo `POST` contendo dados referente a **Users**"""
    try:
        return UsersService.create_user(json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.patch(
    "/{id}",
    response_model=schema.GetUsers,
    status_code=status.HTTP_200_OK,
)
def update_users_by_uuid(
    id: UUID4,
    json_data: schema.PatchUsers,
    session: _db,
    Authentication: str = Depends(auth.Key.n1),
) -> schema.GetUsers:
    """Atualiza um dado na tabela **Users** a partir de um UUID valido"""
    try:
        # Lógica agora chama o serviço
        return UsersService.patch_user(id, json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_users_by_uuid(
    id: UUID4,
    session: _db,
    Authentication: str = Depends(auth.Key.n1),
):
    """Deleta um dado na tabela **Users** a partir do seu UUID"""
    try:

        UsersService.delete_user(id, session)

        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        error.custom_HTTPException(e)


# ============================================
# ENDPOINT MULTI-STEP PARA CADASTRO DE USUÁRIO
# ============================================

@router.post(
    "/wizard",
    response_model=schema.GetUsuarioCompleto,
    status_code=status.HTTP_201_CREATED,
)
def create_user_wizard(
    json_data: schema.PostUsuarioMultiStep,
    session: _db,
    Authentication: str = Depends(auth.Key.n4),
) -> schema.GetUsuarioCompleto:
    """Cria um novo usuário via cadastro Multi-Step (Wizard).
    
    Este endpoint recebe os dados combinados das duas etapas:
    - **Etapa 1:** Informações Pessoais (full_name, email, cpf, departamento_id)
    - **Etapa 2:** Credenciais (password, active, role_ids)
    
    O front-end pode validar cada etapa separadamente usando os schemas:
    - `Etapa1InformacoesPessoais` para validar a primeira etapa
    - `Etapa2Credenciais` para validar a segunda etapa
    
    Returns:
        GetUsuarioCompleto: Dados do usuário criado incluindo nome do departamento.
    """
    try:
        new_user = UsersService.create_user_multistep(json_data, session)
        return UsersService.get_user_completo(new_user)
    except Exception as e:
        error.custom_HTTPException(e)


@router.post(
    "/wizard/validar-etapa1",
    response_model=schema.Etapa1InformacoesPessoais,
    status_code=status.HTTP_200_OK,
)
def validar_etapa1(
    json_data: schema.Etapa1InformacoesPessoais,
    Authentication: str = Depends(auth.Key.n1),
) -> schema.Etapa1InformacoesPessoais:
    """Valida os dados da Etapa 1 do Wizard (Informações Pessoais).
    
    Use este endpoint para validar os dados antes de avançar para a Etapa 2.
    Valida: email único, CPF único e válido, departamento existente e ativo.
    
    Returns:
        Etapa1InformacoesPessoais: Dados validados e normalizados.
    """
    try:
        # Se chegou aqui, a validação do Pydantic já passou
        return json_data
    except Exception as e:
        error.custom_HTTPException(e)


@router.post(
    "/wizard/validar-etapa2",
    response_model=dict,
    status_code=status.HTTP_200_OK,
)
def validar_etapa2(
    json_data: schema.Etapa2Credenciais,
    Authentication: str = Depends(auth.Key.n1),
) -> dict:
    """Valida os dados da Etapa 2 do Wizard (Credenciais).
    
    Use este endpoint para validar os dados antes de submeter o cadastro.
    Valida: senhas conferem, roles existem.
    
    Returns:
        dict: Confirmação de validação bem-sucedida.
    """
    try:
        # Se chegou aqui, a validação do Pydantic já passou
        return {"valid": True, "message": "Dados da Etapa 2 válidos"}
    except Exception as e:
        error.custom_HTTPException(e)
