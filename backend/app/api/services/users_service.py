# app/services/users_service.py

from uuid import UUID
from fastapi import HTTPException

from app import models, schema
from app.db import _db
from app.util import QueryParametersDep


class UsersService:
    """
    Camada de serviço para agrupar operações de CRUD para o modelo Users.
    """

    @staticmethod
    def get_users(query_params: QueryParametersDep):
        """Busca, filtra e pagina os registros de Users.

        Delega a chamada para o método query_params do próprio modelo.

        Args:
            query_params (QueryParametersDep): Objeto encapsulado com os
                parâmetros de consulta.

        Returns:
            dict: Um dicionário contendo a lista de 'items' (Users) e
                  o 'total' de registros encontrados.
        """
        query_args = vars(query_params)
        # Segue o padrão do RolesService, delegando ao modelo
        return models.Users.query_params(**query_args)

    @staticmethod
    def create_user(schema: schema.PostUsers, session: _db):
        """Cria um novo user no banco de dados.

        NOTA: Assume que o modelo 'Users' trata o hashing da senha
        automaticamente quando o atributo 'password' é setado.

        Args:
            schema (PostUsers): Dados de entrada validados (incluindo senha).
            session (Session): Sessão da transação com o banco de dados.

        Returns:
            Users: O objeto Users recém-criado e salvo no banco.
        """
        data = models.Users(**schema.model_dump())
        session.add(data)
        session.commit()
        session.refresh(data)
        return data

    @staticmethod
    def patch_user(id: UUID, schema: schema.PatchUsers, session: _db):
        """Atualiza parcialmente um user existente no banco de dados.

        NOTA: Assume que o modelo 'Users' trata o hashing da senha
        automaticamente se o campo 'password' estiver sendo atualizado.

        Args:
            id (UUID): O ID (UUID) do user a ser atualizado.
            schema (PatchUsers): Dados de entrada com os campos a serem atualizados.
            session (Session): Sessão da transação com o banco de dados.

        Raises:
            HTTPException: Lançada com status 404 se o user com o ID
                           fornecido não for encontrado.

        Returns:
            Users: O objeto Users atualizado.
        """
        user_to_update = session.get(models.Users, id)

        if not user_to_update:
            raise HTTPException(status_code=404, detail="ID não encontrado")

        # Pega apenas os dados que foram enviados
        update_data = schema.model_dump(exclude_unset=True)

        # Atualiza os campos no objeto (ativa setters como o de 'password')
        for key, value in update_data.items():
            setattr(user_to_update, key, value)

        session.add(user_to_update)
        session.commit()
        session.refresh(user_to_update)

        return user_to_update

    @staticmethod
    def delete_user(id: UUID, session: _db):
        """Deleta um user existente do banco de dados.

        Args:
            id (UUID): O ID (UUID) do user a ser deletado.
            session (Session): Sessão da transação com o banco de dados.

        Raises:
            HTTPException: Lançada com status 404 se o user com o ID
                           fornecido não for encontrado.

        Returns:
            Users: O objeto Users que foi deletado (em estado 'detached').
        """
        user_to_delete = session.get(models.Users, id)

        if not user_to_delete:
            raise HTTPException(status_code=404, detail="ID não encontrado")

        session.delete(user_to_delete)
        session.commit()

        return user_to_delete
