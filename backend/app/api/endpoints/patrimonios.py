from fastapi import APIRouter, Response, status
from fastapi.param_functions import Depends
from pydantic.types import UUID4

from app import auth, error, schema
from app.util import QueryParametersDep
from app.db.session import _db
from ..services.patrimonios_service import PatrimoniosService


router = APIRouter(prefix="/patrimonios", tags=["Patrimônios"])


@router.get(
    "/",
    response_model=schema.ResponsePatrimonios,
    status_code=status.HTTP_200_OK,
)
def get_patrimonios(
    query_parameters: QueryParametersDep,
    Authorization: str = Depends(auth.Key.n1),
) -> schema.ResponsePatrimonios:
    """Lista todos os patrimônios com paginação e filtros.

    Args:
        query_parameters (QueryParametersDep): Parâmetros de consulta.

    Returns:
        ResponsePatrimonios: Lista de patrimônios com metadados de paginação.
    """
    try:
        return PatrimoniosService.get_patrimonios(query_parameters)
    except Exception as e:
        error.custom_HTTPException(e)


@router.get(
    "/codigo/{codigo}",
    response_model=schema.GetPatrimonio,
    status_code=status.HTTP_200_OK,
)
def get_patrimonio_by_codigo(
    codigo: str,
    session: _db,
    Authorization: str = Depends(auth.Key.n1),
) -> schema.GetPatrimonio:
    """Busca patrimônio pelo código de etiqueta (RISC-YYYY-XXXX).

    Args:
        codigo (str): Código do patrimônio.

    Returns:
        GetPatrimonio: Dados do patrimônio.
    """
    try:
        return PatrimoniosService.get_patrimonio_by_codigo(codigo, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.get(
    "/{id}",
    response_model=schema.GetPatrimonio,
    status_code=status.HTTP_200_OK,
)
def get_patrimonio_by_id(
    id: UUID4,
    session: _db,
    Authorization: str = Depends(auth.Key.n1),
) -> schema.GetPatrimonio:
    """Busca um patrimônio específico pelo ID.

    Args:
        id (UUID4): ID do patrimônio.

    Returns:
        GetPatrimonio: Dados do patrimônio.
    """
    try:
        return PatrimoniosService.get_patrimonio_by_id(id, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.post(
    "/",
    response_model=schema.GetPatrimonio,
    status_code=status.HTTP_201_CREATED,
)
def create_patrimonio(
    json_data: schema.PostPatrimonio,
    session: _db,
    Authorization: str = Depends(auth.Key.n4),
) -> schema.GetPatrimonio:
    """Cadastra um novo patrimônio.

    Gera código automaticamente (RISC-YYYY-XXXX).
    Valida existência do departamento se fornecido.
    Valida numero_serie obrigatório para EQUIPAMENTO.

    Args:
        json_data (PostPatrimonio): Dados do patrimônio.

    Returns:
        GetPatrimonio: Dados do patrimônio recém-criado.
    """
    try:
        return PatrimoniosService.create_patrimonio(json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.patch(
    "/{id}",
    response_model=schema.GetPatrimonio,
    status_code=status.HTTP_200_OK,
)
def update_patrimonio_by_id(
    id: UUID4,
    json_data: schema.PatchPatrimonio,
    session: _db,
    Authorization: str = Depends(auth.Key.n4),
) -> schema.GetPatrimonio:
    """Atualiza parcialmente um patrimônio.

    Args:
        id (UUID4): ID do patrimônio.
        json_data (PatchPatrimonio): Dados a serem atualizados.

    Returns:
        GetPatrimonio: Dados do patrimônio atualizado.
    """
    try:
        return PatrimoniosService.patch_patrimonio(id, json_data, session)
    except Exception as e:
        error.custom_HTTPException(e)


@router.delete("/{id}")
def delete_patrimonio_by_id(
    id: UUID4,
    session: _db,
    Authorization: str = Depends(auth.Key.n5),
):
    """Deleta um patrimônio (somente ADMIN).

    Args:
        id (UUID4): ID do patrimônio.

    Returns:
        None: 204 No Content em caso de sucesso.
    """
    try:
        PatrimoniosService.delete_patrimonio(id, session)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        error.custom_HTTPException(e)
