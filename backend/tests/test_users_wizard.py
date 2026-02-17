"""
Testes do módulo de Usuários Multi-Step / Wizard (FASE 2).

Usa nomes/emails/CPFs únicos para evitar conflito no banco.
"""

import uuid
import random
import pytest
from app.core.config import settings

API_PREFIX = settings.API_URL_PREFIX


def unique_email(prefix: str) -> str:
    """Gera email único."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@teste.com"


def unique_name(prefix: str) -> str:
    """Gera nome único."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def gerar_cpf_valido() -> str:
    """Gera um CPF válido aleatório para testes."""
    digits = [random.randint(0, 9) for _ in range(9)]
    # Evitar sequências iguais
    while len(set(digits)) == 1:
        digits = [random.randint(0, 9) for _ in range(9)]
    
    # Primeiro dígito verificador
    weights1 = list(range(10, 1, -1))
    soma1 = sum(d * w for d, w in zip(digits, weights1))
    resto1 = soma1 % 11
    dv1 = 0 if resto1 < 2 else 11 - resto1
    digits.append(dv1)
    
    # Segundo dígito verificador
    weights2 = list(range(11, 1, -1))
    soma2 = sum(d * w for d, w in zip(digits, weights2))
    resto2 = soma2 % 11
    dv2 = 0 if resto2 < 2 else 11 - resto2
    digits.append(dv2)
    
    return ''.join(str(d) for d in digits)


@pytest.fixture(scope="module")
def departamento_ativo(client):
    """Cria um departamento ativo para usar nos testes de usuários."""
    nome = unique_name("DeptWizard")
    response = client.post(
        f"{API_PREFIX}/departamentos/",
        json={
            "nome": nome,
            "descricao": "Departamento para testes do wizard",
            "ativo": True,
        },
    )
    assert response.status_code == 201, f"Falha ao criar departamento: {response.json()}"
    return response.json()


class TestValidarEtapa1:
    """Testes para POST /users/wizard/validar-etapa1"""

    def test_etapa1_dados_validos(self, client, departamento_ativo):
        """Deve validar dados pessoais válidos."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "full_name": "João da Silva",
                "email": unique_email("joao.etapa1"),
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
            },
        )
        assert response.status_code == 200

    def test_etapa1_sem_nome(self, client, departamento_ativo):
        """Deve rejeitar sem nome completo."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "email": unique_email("sem.nome"),
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
            },
        )
        assert response.status_code == 422

    def test_etapa1_sem_email(self, client, departamento_ativo):
        """Deve rejeitar sem email."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "full_name": "Teste Sem Email",
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
            },
        )
        assert response.status_code == 422

    def test_etapa1_sem_cpf(self, client, departamento_ativo):
        """Deve rejeitar sem CPF."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "full_name": "Teste Sem CPF",
                "email": unique_email("sem.cpf"),
                "departamento_id": departamento_ativo["id"],
            },
        )
        assert response.status_code == 422

    def test_etapa1_sem_departamento(self, client):
        """Deve rejeitar sem departamento_id."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "full_name": "Teste Sem Dept",
                "email": unique_email("sem.dept"),
                "cpf": gerar_cpf_valido(),
            },
        )
        assert response.status_code == 422

    def test_etapa1_departamento_inexistente(self, client):
        """Deve rejeitar departamento que não existe."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa1",
            json={
                "full_name": "Teste Dept Fake",
                "email": unique_email("dept.fake"),
                "cpf": gerar_cpf_valido(),
                "departamento_id": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
            },
        )
        assert response.status_code in [404, 422]


class TestValidarEtapa2:
    """Testes para POST /users/wizard/validar-etapa2"""

    def test_etapa2_dados_validos(self, client):
        """Deve validar credenciais válidas."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa2",
            json={
                "password": "senha123",
                "password_confirm": "senha123",
                "active": True,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True

    def test_etapa2_senhas_diferentes(self, client):
        """Deve rejeitar senhas que não conferem."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa2",
            json={
                "password": "senha123",
                "password_confirm": "outra_senha",
                "active": True,
            },
        )
        assert response.status_code == 422

    def test_etapa2_senha_curta(self, client):
        """Deve rejeitar senha menor que 6 caracteres."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa2",
            json={
                "password": "123",
                "password_confirm": "123",
                "active": True,
            },
        )
        assert response.status_code == 422

    def test_etapa2_sem_senha(self, client):
        """Deve rejeitar sem senha."""
        response = client.post(
            f"{API_PREFIX}/users/wizard/validar-etapa2",
            json={
                "password_confirm": "senha123",
                "active": True,
            },
        )
        assert response.status_code == 422


class TestCriarUsuarioWizard:
    """Testes para POST /users/wizard"""

    def test_criar_usuario_wizard_sucesso(self, client, departamento_ativo):
        """Deve criar um usuário completo via wizard."""
        response = client.post(
            f"{API_PREFIX}/users/wizard",
            json={
                "full_name": "Maria Oliveira",
                "email": unique_email("maria.wizard"),
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
                "password": "senha123",
                "active": True,
            },
        )
        assert response.status_code == 201, f"Falha: {response.json()}"
        data = response.json()
        assert data["departamento_id"] == departamento_ativo["id"]
        assert "id" in data

    def test_criar_usuario_sem_campo_obrigatorio(self, client, departamento_ativo):
        """Deve rejeitar criação sem campo obrigatório."""
        response = client.post(
            f"{API_PREFIX}/users/wizard",
            json={
                "full_name": "Sem Email",
                # falta email
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
                "password": "senha123",
            },
        )
        assert response.status_code == 422

    def test_criar_usuario_email_duplicado(self, client, departamento_ativo):
        """Deve rejeitar email já cadastrado."""
        email = unique_email("duplicado.wizard")
        # Primeiro, criar o usuário
        first = client.post(
            f"{API_PREFIX}/users/wizard",
            json={
                "full_name": "Primeiro Cadastro",
                "email": email,
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
                "password": "senha123",
                "active": True,
            },
        )
        # Tentar duplicar com mesmo email
        response = client.post(
            f"{API_PREFIX}/users/wizard",
            json={
                "full_name": "Segundo Cadastro",
                "email": email,
                "cpf": gerar_cpf_valido(),
                "departamento_id": departamento_ativo["id"],
                "password": "senha123",
                "active": True,
            },
        )
        assert response.status_code in [409, 422]
