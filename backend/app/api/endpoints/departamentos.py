from fastapi import APIRouter, Response, status
from fastapi.param_functions import Depends
from pydantic.types import UUID4

from app import auth, error, schema
from app.util import QueryParametersDep
from app.db.session import _db
from ..services.departamentos_service import DepartamentosService


router = APIRouter(prefix="/departamentos", tags=["Departamentos"])


@router.get(
    "/",
    response_model=schema.ResponseDepartamentos,
    status_code=status.HTTP_200_OK,
)
def get_departamentos(
    query_parameters: QueryParametersDep,
    Authorization: str = Depends(auth.Key.n1),
) -> schema.ResponseDepartamentos:
    """Lista todos os departamentos com paginação e filtros.

    Args:
        query_parameters (QueryParametersDep): Parâmetros de consulta (paginação, filtros).

    Returns:
        ResponseDepartamentos: Lista de departamentos com metadados de paginação.
    """
    try:
        return DepartamentosService.get_departamentos(query_parameters)
    except Exception as e:
        error.custom_HTTPException(e)


@router.get(
    "/{id}",
    response_model=schema.GetDepartamento,
    status_code=status.HTTP_200_OK,
)
def get_departamento_by_id(
    id: UUID4,
    session: _db,
    Authorization: str = Depends(auth.Key.n1),
) -> schema.GetDepartamento:
    """Busca um departamento específico pelo ID.

    Args:
        id (UUID4): ID do departamento.

    Returns:
        GetDepartamento: Dados do departamento.
    """
    try:
        return DepartamentosService.get_departamento_by_id(id, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.post(
    "/", 
    response_model=schema.GetDepartamento, 
    status_code=status.HTTP_201_CREATED
)
def create_departamento(
    json_data: schema.PostDepartamento,
    session: _db,
    Authorization: str = Depends(auth.Key.n4),
) -> schema.GetDepartamento:
    """Cria um novo departamento.

    RN-DEPT-001: Nome deve ser único.

    Args:
        json_data (PostDepartamento): Dados do departamento a ser criado.

    Returns:
        GetDepartamento: Dados do departamento recém-criado.
    """
    try:
        return DepartamentosService.create_departamento(json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.patch(
    "/{id}", 
    response_model=schema.GetDepartamento, 
    status_code=status.HTTP_200_OK
)
def update_departamento_by_id(
    id: UUID4,
    json_data: schema.PatchDepartamento,
    session: _db,
    Authorization: str = Depends(auth.Key.n4),
) -> schema.GetDepartamento:
    """Atualiza parcialmente um departamento existente.

    Args:
        id (UUID4): ID do departamento a ser atualizado.
        json_data (PatchDepartamento): Dados a serem atualizados.

    Returns:
        GetDepartamento: Dados do departamento atualizado.
    """
    try:
        return DepartamentosService.patch_departamento(id, json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.delete("/{id}")
def delete_departamento_by_id(
    id: UUID4,
    session: _db,
    Authorization: str = Depends(auth.Key.n5),
):
    """Deleta um departamento existente.

    RN-DEPT-002: Não permite exclusão se houver usuários vinculados.

    Args:
        id (UUID4): ID do departamento a ser deletado.

    Returns:
        None: Retorna 204 No Content em caso de sucesso.
    """
    try:
        DepartamentosService.delete_departamento(id, session)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        error.custom_HTTPException(e)
