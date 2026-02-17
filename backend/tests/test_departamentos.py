"""
Testes do módulo de Departamentos (FASE 1).

Testa os endpoints CRUD: GET, POST, PATCH, DELETE.
Usa nomes únicos (com UUID suffix) para evitar conflito com dados existentes.
"""

import uuid
import pytest
from app.core.config import settings

API_PREFIX = settings.API_URL_PREFIX


def unique_name(prefix: str) -> str:
    """Gera nome único para evitar conflito no banco entre execuções."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


class TestCriarDepartamento:
    """Testes para POST /departamentos"""

    def test_criar_departamento_sucesso(self, client):
        """Deve criar um departamento com dados válidos."""
        nome = unique_name("TI")
        response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={
                "nome": nome,
                "descricao": "Departamento de TI",
                "ativo": True,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["nome"] == nome
        assert data["descricao"] == "Departamento de TI"
        assert data["ativo"] is True
        assert "id" in data

    def test_criar_departamento_sem_descricao(self, client):
        """Deve criar um departamento sem descrição (opcional)."""
        nome = unique_name("RH")
        response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["nome"] == nome
        assert data["ativo"] is True  # default

    def test_criar_departamento_nome_duplicado(self, client):
        """RN-DEPT-001: Não deve permitir nomes duplicados."""
        nome = unique_name("Financeiro")
        # Primeiro cria
        client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        # Tenta duplicar
        response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert response.status_code in [409, 422]

    def test_criar_departamento_sem_nome(self, client):
        """Deve rejeitar criação sem nome."""
        response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"descricao": "Sem nome"},
        )
        assert response.status_code == 422

    def test_criar_departamento_nome_curto(self, client):
        """Deve rejeitar nome com menos de 2 caracteres."""
        response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": "A"},
        )
        assert response.status_code == 422


class TestListarDepartamentos:
    """Testes para GET /departamentos"""

    def test_listar_departamentos(self, client):
        """Deve listar todos os departamentos."""
        response = client.get(f"{API_PREFIX}/departamentos/")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "meta" in data
        assert len(data["data"]) >= 1


class TestBuscarDepartamento:
    """Testes para GET /departamentos/{id}"""

    def test_buscar_departamento_existente(self, client):
        """Deve retornar um departamento existente pelo ID."""
        nome = unique_name("Logistica")
        create_response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert create_response.status_code == 201, f"Falha ao criar: {create_response.json()}"
        dept_id = create_response.json()["id"]

        response = client.get(f"{API_PREFIX}/departamentos/{dept_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["nome"] == nome
        assert data["id"] == dept_id

    def test_buscar_departamento_inexistente(self, client):
        """Deve retornar 404 para ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.get(f"{API_PREFIX}/departamentos/{fake_uuid}")
        assert response.status_code == 404


class TestAtualizarDepartamento:
    """Testes para PATCH /departamentos/{id}"""

    def test_atualizar_nome(self, client):
        """Deve atualizar o nome do departamento."""
        nome_original = unique_name("Admin")
        nome_novo = unique_name("AdminGeral")

        create_response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome_original},
        )
        assert create_response.status_code == 201, f"Falha ao criar: {create_response.json()}"
        dept_id = create_response.json()["id"]

        response = client.patch(
            f"{API_PREFIX}/departamentos/{dept_id}",
            json={"nome": nome_novo},
        )
        assert response.status_code == 200
        assert response.json()["nome"] == nome_novo

    def test_atualizar_descricao(self, client):
        """Deve atualizar a descrição sem alterar outros campos."""
        nome = unique_name("Marketing")
        create_response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert create_response.status_code == 201, f"Falha ao criar: {create_response.json()}"
        dept_id = create_response.json()["id"]

        response = client.patch(
            f"{API_PREFIX}/departamentos/{dept_id}",
            json={"descricao": "Marketing Digital"},
        )
        assert response.status_code == 200
        assert response.json()["descricao"] == "Marketing Digital"

    def test_desativar_departamento(self, client):
        """Deve desativar um departamento."""
        nome = unique_name("Compras")
        create_response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert create_response.status_code == 201, f"Falha ao criar: {create_response.json()}"
        dept_id = create_response.json()["id"]

        response = client.patch(
            f"{API_PREFIX}/departamentos/{dept_id}",
            json={"ativo": False},
        )
        assert response.status_code == 200
        assert response.json()["ativo"] is False

    def test_atualizar_departamento_inexistente(self, client):
        """Deve retornar 404 para ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.patch(
            f"{API_PREFIX}/departamentos/{fake_uuid}",
            json={"nome": "Novo Nome"},
        )
        assert response.status_code == 404


class TestDeletarDepartamento:
    """Testes para DELETE /departamentos/{id}"""

    def test_deletar_departamento_sucesso(self, client):
        """Deve deletar um departamento sem usuários vinculados."""
        nome = unique_name("ParaDeletar")
        create_response = client.post(
            f"{API_PREFIX}/departamentos/",
            json={"nome": nome},
        )
        assert create_response.status_code == 201, f"Falha ao criar: {create_response.json()}"
        dept_id = create_response.json()["id"]

        response = client.delete(f"{API_PREFIX}/departamentos/{dept_id}")
        assert response.status_code == 204

        # Confirmar que não existe mais
        get_response = client.get(f"{API_PREFIX}/departamentos/{dept_id}")
        assert get_response.status_code == 404

    def test_deletar_departamento_inexistente(self, client):
        """Deve retornar 404 para ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.delete(f"{API_PREFIX}/departamentos/{fake_uuid}")
        assert response.status_code == 404
