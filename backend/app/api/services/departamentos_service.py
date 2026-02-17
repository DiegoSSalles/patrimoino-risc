from uuid import UUID

from fastapi import HTTPException

from app.schema import PatchDepartamento, PostDepartamento
from app.db import _db
from app.models import Departamentos, Users
from app.util import QueryParametersDep


class DepartamentosService:
    """
    Camada de serviço para agrupar operações de CRUD para o modelo Departamentos.
    """

    @staticmethod
    def get_departamentos(query_params: QueryParametersDep):
        """Busca, filtra e pagina os registros de Departamentos.

        Utiliza os parâmetros de consulta fornecidos para filtrar
        e formatar a resposta da listagem.

        Args:
            query_params (QueryParametersDep): Objeto encapsulado com os
                parâmetros de consulta.

        Returns:
            dict: Um dicionário contendo a lista de 'items' (Departamentos) e
                  o 'total' de registros encontrados.
        """

        query_args = vars(query_params)
       
        return Departamentos.query_params(**query_args)

    @staticmethod
    def get_departamento_by_id(id: UUID, session: _db):
        """Busca um departamento pelo ID.

        Args:
            id (UUID): ID do departamento.
            session (_db): Sessão da transação com o banco de dados.

        Raises:
            HTTPException: 404 se não encontrado.

        Returns:
            Departamentos: O objeto Departamentos encontrado.
        """
        departamento = session.get(Departamentos, id)
        
        if not departamento:
            raise HTTPException(status_code=404, detail="Departamento não encontrado")
        
        return departamento

    @staticmethod
    def create_departamento(schema: PostDepartamento, session: _db):
        """Cria um novo departamento no banco de dados.

        RN-DEPT-001: Validação de unicidade do nome é feita no schema.

        Args:
            schema (PostDepartamento): Dados de entrada validados.
            session (_db): Sessão da transação com o banco de dados.

        Returns:
            Departamentos: O objeto Departamentos recém-criado.
        """
        data = Departamentos(**schema.model_dump())
        session.add(data)
        session.commit()
        session.refresh(data)
        return data

    @staticmethod
    def patch_departamento(id: UUID, schema: PatchDepartamento, session: _db):
        """Atualiza parcialmente um departamento existente.

        Apenas os campos presentes no `schema` serão atualizados.

        Args:
            id (UUID): O ID do departamento a ser atualizado.
            schema (PatchDepartamento): Dados a serem atualizados.
            session (_db): Sessão da transação com o banco de dados.

        Raises:
            HTTPException: 404 se não encontrado.
            HTTPException: 409 se nome já existir em outro departamento.

        Returns:
            Departamentos: O objeto Departamentos atualizado.
        """
        departamento_to_update = session.get(Departamentos, id)

        if not departamento_to_update:
            raise HTTPException(status_code=404, detail="Departamento não encontrado")

        update_data = schema.model_dump(exclude_unset=True)

        # Verificar unicidade do nome se estiver sendo atualizado
        if "nome" in update_data:
            existing = Departamentos.get("nome", update_data["nome"])
            if existing and str(existing.id) != str(id):
                raise HTTPException(
                    status_code=409, 
                    detail=f"Já existe um departamento com o nome '{update_data['nome']}'"
                )

        for key, value in update_data.items():
            setattr(departamento_to_update, key, value)

        session.add(departamento_to_update)
        session.commit()
        session.refresh(departamento_to_update)

        return departamento_to_update

    @staticmethod
    def delete_departamento(id: UUID, session: _db):
        """Deleta um departamento existente do banco de dados.

        RN-DEPT-002: Não permite exclusão se houver usuários vinculados.

        Args:
            id (UUID): O ID do departamento a ser deletado.
            session (_db): Sessão da transação com o banco de dados.

        Raises:
            HTTPException: 404 se não encontrado.
            HTTPException: 409 se houver usuários vinculados.
        """
        departamento_to_delete = session.get(Departamentos, id)

        if not departamento_to_delete:
            raise HTTPException(status_code=404, detail="Departamento não encontrado")

        # RN-DEPT-002: Verificar se há usuários vinculados
        usuarios_vinculados = session.query(Users).filter(
            Users.departamento_id == id
        ).first()
        
        if usuarios_vinculados:
            raise HTTPException(
                status_code=409,
                detail="Não é possível excluir o departamento. Existem usuários vinculados. "
                       "Transfira os usuários para outro departamento primeiro."
            )

        session.delete(departamento_to_delete)
        session.commit()
