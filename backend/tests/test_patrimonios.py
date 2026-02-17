"""
Testes do módulo de Patrimônios (FASE 3).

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


def create_departamento(client):
    """Helper: cria um departamento e retorna o ID."""
    nome = unique_name("UnidadeTest")
    response = client.post(
        f"{API_PREFIX}/departamentos/",
        json={"nome": nome, "descricao": "Departamento para testes de patrimônio"},
    )
    assert response.status_code == 201, f"Falha ao criar departamento: {response.json()}"
    return response.json()["id"]


class TestCriarPatrimonio:
    """Testes para POST /patrimonios"""

    def test_criar_mobiliario_sucesso(self, client):
        """Deve criar patrimônio MOBILIARIO sem numero_serie."""
        dept_id = create_departamento(client)
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {
                    "departamento_id": dept_id,
                    "responsavel_nome": "João da Silva",
                    "projeto": "Modernização",
                },
                "item": {
                    "nome": unique_name("Mesa"),
                    "categoria": "MOBILIARIO",
                    "tipo": "Mesa",
                    "quantidade": 1,
                    "descricao": "Mesa de escritório em L",
                },
                "financeiro": {
                    "fornecedor": "Office Design S.A.",
                    "data_aquisicao": "2026-01-27",
                    "valor_unitario": 850.00,
                },
                "arquivos": {},
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["nome"].startswith("Mesa")
        assert data["categoria"] == "MOBILIARIO"
        assert data["codigo_patrimonio"].startswith("RISC-")
        assert data["numero_serie"] is None
        assert data["departamento"] is not None

    def test_criar_equipamento_com_numero_serie(self, client):
        """Deve criar patrimônio EQUIPAMENTO com numero_serie."""
        dept_id = create_departamento(client)
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {"departamento_id": dept_id},
                "item": {
                    "nome": unique_name("Notebook"),
                    "categoria": "EQUIPAMENTO",
                    "tipo": "Notebook",
                    "numero_serie": "SN-ABC-12345",
                    "quantidade": 1,
                },
                "financeiro": {"valor_unitario": 4500.00},
                "arquivos": {},
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["categoria"] == "EQUIPAMENTO"
        assert data["numero_serie"] == "SN-ABC-12345"

    def test_criar_equipamento_sem_numero_serie_falha(self, client):
        """RN-PAT-001: Deve rejeitar EQUIPAMENTO sem numero_serie."""
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {},
                "item": {
                    "nome": unique_name("Monitor"),
                    "categoria": "EQUIPAMENTO",
                    "tipo": "Monitor",
                },
                "financeiro": {},
                "arquivos": {},
            },
        )
        assert response.status_code == 422

    def test_codigo_gerado_automaticamente(self, client):
        """RN-PAT-002: Código deve ser gerado no formato RISC-YYYY-XXXX."""
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {},
                "item": {
                    "nome": unique_name("Cadeira"),
                    "categoria": "MOBILIARIO",
                    "tipo": "Cadeira",
                },
                "financeiro": {},
                "arquivos": {},
            },
        )
        assert response.status_code == 201
        codigo = response.json()["codigo_patrimonio"]
        assert codigo.startswith("RISC-")
        # Formato RISC-YYYY-XXXX
        parts = codigo.split("-")
        assert len(parts) == 3
        assert len(parts[1]) == 4  # ano
        assert len(parts[2]) == 4  # sequencial

    def test_criar_sem_nome_falha(self, client):
        """Deve rejeitar criação sem campo obrigatório 'nome'."""
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {},
                "item": {
                    "categoria": "MOBILIARIO",
                },
                "financeiro": {},
                "arquivos": {},
            },
        )
        assert response.status_code == 422

    def test_criar_com_departamento_inexistente(self, client):
        """Deve rejeitar se departamento_id não existir."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "identificacao": {"departamento_id": fake_uuid},
                "item": {
                    "nome": unique_name("Estante"),
                    "categoria": "MOBILIARIO",
                },
                "financeiro": {},
                "arquivos": {},
            },
        )
        assert response.status_code == 404

    def test_criar_patrimonio_campos_minimos(self, client):
        """Deve criar patrimônio com apenas os campos obrigatórios."""
        response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "item": {
                    "nome": unique_name("Armario"),
                    "categoria": "MOBILIARIO",
                },
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["quantidade"] == 1
        assert data["departamento"] is None


class TestListarPatrimonios:
    """Testes para GET /patrimonios"""

    def test_listar_patrimonios(self, client):
        """Deve listar patrimônios com paginação."""
        response = client.get(f"{API_PREFIX}/patrimonios/")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "meta" in data


class TestBuscarPatrimonio:
    """Testes para GET /patrimonios/{id} e GET /patrimonios/codigo/{codigo}"""

    def test_buscar_por_id_existente(self, client):
        """Deve retornar patrimônio por ID."""
        create_response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "item": {
                    "nome": unique_name("Prateleira"),
                    "categoria": "MOBILIARIO",
                },
            },
        )
        assert create_response.status_code == 201
        pat_id = create_response.json()["id"]

        response = client.get(f"{API_PREFIX}/patrimonios/{pat_id}")
        assert response.status_code == 200
        assert response.json()["id"] == pat_id

    def test_buscar_por_id_inexistente(self, client):
        """Deve retornar 404 para ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.get(f"{API_PREFIX}/patrimonios/{fake_uuid}")
        assert response.status_code == 404

    def test_buscar_por_codigo(self, client):
        """Deve retornar patrimônio pelo código de etiqueta."""
        create_response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "item": {
                    "nome": unique_name("Gaveta"),
                    "categoria": "MOBILIARIO",
                },
            },
        )
        assert create_response.status_code == 201
        codigo = create_response.json()["codigo_patrimonio"]

        response = client.get(f"{API_PREFIX}/patrimonios/codigo/{codigo}")
        assert response.status_code == 200
        assert response.json()["codigo_patrimonio"] == codigo

    def test_buscar_por_codigo_inexistente(self, client):
        """Deve retornar 404 para código inexistente."""
        response = client.get(f"{API_PREFIX}/patrimonios/codigo/RISC-9999-9999")
        assert response.status_code == 404


class TestAtualizarPatrimonio:
    """Testes para PATCH /patrimonios/{id}"""

    def test_patch_nome(self, client):
        """Deve atualizar parcialmente o nome do patrimônio."""
        create_response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "item": {
                    "nome": unique_name("Banco"),
                    "categoria": "MOBILIARIO",
                },
            },
        )
        assert create_response.status_code == 201
        pat_id = create_response.json()["id"]

        novo_nome = unique_name("BancoAtualizado")
        response = client.patch(
            f"{API_PREFIX}/patrimonios/{pat_id}",
            json={"nome": novo_nome},
        )
        assert response.status_code == 200
        assert response.json()["nome"] == novo_nome

    def test_patch_inexistente(self, client):
        """Deve retornar 404 para PATCH em ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.patch(
            f"{API_PREFIX}/patrimonios/{fake_uuid}",
            json={"nome": "Teste"},
        )
        assert response.status_code == 404


class TestDeletarPatrimonio:
    """Testes para DELETE /patrimonios/{id}"""

    def test_deletar_sucesso(self, client):
        """Deve deletar um patrimônio existente."""
        create_response = client.post(
            f"{API_PREFIX}/patrimonios/",
            json={
                "item": {
                    "nome": unique_name("ParaDeletar"),
                    "categoria": "MOBILIARIO",
                },
            },
        )
        assert create_response.status_code == 201
        pat_id = create_response.json()["id"]

        response = client.delete(f"{API_PREFIX}/patrimonios/{pat_id}")
        assert response.status_code == 204

        # Confirmar que não existe mais
        get_response = client.get(f"{API_PREFIX}/patrimonios/{pat_id}")
        assert get_response.status_code == 404

    def test_deletar_inexistente(self, client):
        """Deve retornar 404 para DELETE em ID inexistente."""
        fake_uuid = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
        response = client.delete(f"{API_PREFIX}/patrimonios/{fake_uuid}")
        assert response.status_code == 404
