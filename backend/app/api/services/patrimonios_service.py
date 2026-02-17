from uuid import UUID

from fastapi import HTTPException

from app.schema import PostPatrimonio, PatchPatrimonio
from app.db import _db
from app.models import Departamentos, Patrimonios
from app.util import QueryParametersDep
from app.util.codigo_generator import gerar_codigo_patrimonio


class PatrimoniosService:
    """
    Camada de serviço para operações CRUD do modelo Patrimonios.
    """

    @staticmethod
    def get_patrimonios(query_params: QueryParametersDep):
        """Busca, filtra e pagina os registros de Patrimônios.

        Args:
            query_params (QueryParametersDep): Parâmetros de consulta.

        Returns:
            dict: Lista de patrimônios com metadados de paginação.
        """
        query_args = vars(query_params)
        return Patrimonios.query_params(**query_args)

    @staticmethod
    def get_patrimonio_by_id(id: UUID, session: _db):
        """Busca um patrimônio pelo ID.

        Args:
            id (UUID): ID do patrimônio.
            session (_db): Sessão do banco.

        Raises:
            HTTPException: 404 se não encontrado.

        Returns:
            Patrimonios: O objeto encontrado.
        """
        patrimonio = session.get(Patrimonios, id)

        if not patrimonio:
            raise HTTPException(status_code=404, detail="Patrimônio não encontrado")

        return patrimonio

    @staticmethod
    def get_patrimonio_by_codigo(codigo: str, session: _db):
        """Busca um patrimônio pelo código de etiqueta.

        Args:
            codigo (str): Código no formato RISC-YYYY-XXXX.
            session (_db): Sessão do banco.

        Raises:
            HTTPException: 404 se não encontrado.

        Returns:
            Patrimonios: O objeto encontrado.
        """
        patrimonio = session.query(Patrimonios).filter(
            Patrimonios.codigo_patrimonio == codigo
        ).first()

        if not patrimonio:
            raise HTTPException(
                status_code=404,
                detail=f"Patrimônio com código '{codigo}' não encontrado",
            )

        return patrimonio

    @staticmethod
    def create_patrimonio(schema: PostPatrimonio, session: _db):
        """Cria um novo patrimônio.

        Valida existência do departamento (RN-UN-001) e gera código
        automaticamente (RN-PAT-002).

        Args:
            schema (PostPatrimonio): Dados de entrada validados.
            session (_db): Sessão do banco.

        Raises:
            HTTPException: 404 se departamento não existe.

        Returns:
            Patrimonios: O objeto recém-criado.
        """
        # RN-UN-001: Validar existência do departamento
        if schema.identificacao.departamento_id:
            departamento = session.get(
                Departamentos, schema.identificacao.departamento_id
            )
            if not departamento:
                raise HTTPException(
                    status_code=404,
                    detail=f"Departamento com ID {schema.identificacao.departamento_id} "
                    "não encontrado. Cadastre o departamento antes de vincular patrimônios.",
                )

        # RN-PAT-002: Gerar código automaticamente
        codigo = gerar_codigo_patrimonio()

        # Converter schema composto para dict plano
        model_data = schema.to_model_dict()
        model_data["codigo_patrimonio"] = codigo

        data = Patrimonios(**model_data)
        session.add(data)
        session.commit()
        session.refresh(data)
        return data

    @staticmethod
    def patch_patrimonio(id: UUID, schema: PatchPatrimonio, session: _db):
        """Atualiza parcialmente um patrimônio existente.

        Args:
            id (UUID): ID do patrimônio.
            schema (PatchPatrimonio): Dados a serem atualizados.
            session (_db): Sessão do banco.

        Raises:
            HTTPException: 404 se não encontrado.
            HTTPException: 404 se departamento_id não existe.

        Returns:
            Patrimonios: O objeto atualizado.
        """
        patrimonio_to_update = session.get(Patrimonios, id)

        if not patrimonio_to_update:
            raise HTTPException(status_code=404, detail="Patrimônio não encontrado")

        update_data = schema.model_dump(exclude_unset=True)

        # Validar departamento se estiver sendo atualizado
        if "departamento_id" in update_data and update_data["departamento_id"]:
            departamento = session.get(Departamentos, update_data["departamento_id"])
            if not departamento:
                raise HTTPException(
                    status_code=404,
                    detail=f"Departamento com ID {update_data['departamento_id']} não encontrado.",
                )

        # Converter categoria para valor string se presente
        if "categoria" in update_data and update_data["categoria"]:
            update_data["categoria"] = update_data["categoria"].value

        for key, value in update_data.items():
            setattr(patrimonio_to_update, key, value)

        session.add(patrimonio_to_update)
        session.commit()
        session.refresh(patrimonio_to_update)

        return patrimonio_to_update

    @staticmethod
    def delete_patrimonio(id: UUID, session: _db):
        """Deleta um patrimônio existente.

        Args:
            id (UUID): ID do patrimônio.
            session (_db): Sessão do banco.

        Raises:
            HTTPException: 404 se não encontrado.
        """
        patrimonio_to_delete = session.get(Patrimonios, id)

        if not patrimonio_to_delete:
            raise HTTPException(status_code=404, detail="Patrimônio não encontrado")

        session.delete(patrimonio_to_delete)
        session.commit()
