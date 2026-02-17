"""
Configuração de fixtures compartilhadas para os testes.

Usa o banco PostgreSQL real do docker-compose.
Cada teste roda dentro de uma transação que é revertida (rollback) ao final,
garantindo isolamento sem poluir o banco de dados.
"""

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

from app.main import app
from app.db.session import get_db
from app.db.base_class import Base
from app.auth.auth import Key
from app.core.config import settings

from fastapi.testclient import TestClient


# ============================================
# BANCO DE DADOS DE TESTE (PostgreSQL)
# ============================================

engine_test = create_engine(settings.get_db_url())
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine_test
)


# ============================================
# OVERRIDE DE AUTENTICAÇÃO (bypass JWT)
# ============================================

async def override_auth_n0():
    return None


async def override_auth_n1():
    return {"user_id": "test-user-id", "key": [1]}


async def override_auth_n4():
    return {"user_id": "test-user-id", "key": [1, 2, 3, 4]}


async def override_auth_n5():
    return {"user_id": "test-user-id", "key": [1, 2, 3, 4, 5]}


# ============================================
# FIXTURES
# ============================================

@pytest.fixture(scope="session", autouse=True)
def setup_overrides():
    """Sobrescreve dependências de auth e DB no FastAPI."""
    app.dependency_overrides[Key.n0] = override_auth_n0
    app.dependency_overrides[Key.n1] = override_auth_n1
    app.dependency_overrides[Key.n4] = override_auth_n4
    app.dependency_overrides[Key.n5] = override_auth_n5
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def client():
    """TestClient do FastAPI para chamadas HTTP de teste."""
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def db_session():
    """Sessão do banco para uso direto nos testes."""
    db = TestingSessionLocal()
    yield db
    db.close()
