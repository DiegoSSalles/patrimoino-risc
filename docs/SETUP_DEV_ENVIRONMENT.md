# 🚀 Guia de Configuração do Ambiente de Desenvolvimento

## Sistema de Gestão de Patrimônios RISC - Backend

**Versão:** 1.0  
**Data:** 2026-02-02

---

## 📋 Índice

1. [Pré-requisitos](#1-pré-requisitos)
2. [Instalação de Ferramentas](#2-instalação-de-ferramentas)
3. [Clone e Configuração do Projeto](#3-clone-e-configuração-do-projeto)
4. [Configuração de Variáveis de Ambiente](#4-configuração-de-variáveis-de-ambiente)
5. [Configuração do Banco de Dados](#5-configuração-do-banco-de-dados)
6. [Criação do Ambiente Virtual Python](#6-criação-do-ambiente-virtual-python)
7. [Executando o Projeto](#7-executando-o-projeto)
8. [Migrações com Alembic](#8-migrações-com-alembic)
9. [Verificação Final](#9-verificação-final)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Pré-requisitos

Antes de iniciar, você precisa ter instalado na sua máquina:

| Ferramenta | Versão Mínima | Verificar Instalação |
|------------|---------------|----------------------|
| **Git** | 2.x | `git --version` |
| **Docker** | 24.x | `docker --version` |
| **Docker Compose** | 2.x | `docker compose version` |
| **Python** | 3.12+ | `python --version` |
| **uv** (recomendado) | Última | `uv --version` |

---

## 2. Instalação de Ferramentas

### 2.1 Git

```bash
# Fedora/RHEL
sudo dnf install git

# Ubuntu/Debian
sudo apt install git

# Verificar instalação
git --version
```

### 2.2 Docker e Docker Compose

```bash
# Fedora
sudo dnf install docker docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker $USER

# IMPORTANTE: Faça logout e login para aplicar as permissões do grupo docker

# Verificar instalação
docker --version
docker compose version
```

### 2.3 Python 3.12+

```bash
# Fedora
sudo dnf install python3.12 python3.12-devel

# Ubuntu/Debian (pode precisar de PPA)
sudo apt install python3.12 python3.12-venv python3.12-dev

# Verificar versão
python3.12 --version
```

### 2.4 UV (Gerenciador de Pacotes Python - Recomendado)

O projeto usa **uv** como gerenciador de pacotes. É mais rápido que pip/poetry:

```bash
# Instalação via curl (Linux/macOS)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Ou via pipx
pipx install uv

# Verificar instalação
uv --version
```

> [!TIP]
> O `uv` é compatível com `pip` e `poetry`. Se preferir, você pode usar `pip` com `requirements.txt`.

---

## 3. Clone e Configuração do Projeto

### 3.1 Clonar o Repositório

```bash
# Via HTTPS
git clone https://gitlab.risc.unemat.br/risc/patrimonio-risc/backend.git

# Ou via SSH (requer chave SSH configurada no GitLab)
git clone git@gitlab.risc.unemat.br:risc/patrimonio-risc/backend.git

# Entrar no diretório
cd backend
```

### 3.2 Estrutura do Projeto

```
backend/
├── app/                    # Código fonte da aplicação
│   ├── api/                # Endpoints e services
│   ├── auth/               # Autenticação e JWT
│   ├── core/               # Configurações centrais
│   ├── db/                 # Banco de dados e sessões
│   ├── models/             # Modelos SQLAlchemy
│   ├── schema/             # Schemas Pydantic
│   ├── util/               # Utilitários
│   └── main.py             # Ponto de entrada FastAPI
├── alembic/                # Migrações do banco de dados
├── tests/                  # Testes automatizados
├── docker-compose.yml      # Configuração Docker
├── Dockerfile              # Build da imagem
├── pyproject.toml          # Dependências (uv/pip)
├── requirements.txt        # Dependências (pip fallback)
└── .env                    # Variáveis de ambiente (não versionado)
```

---

## 4. Configuração de Variáveis de Ambiente

### 4.1 Criar arquivo `.env`

Copie o arquivo de exemplo e personalize:

```bash
cp .env_example .env
```

### 4.2 Editar o `.env`

Abra o arquivo `.env` e configure as variáveis. Aqui está um exemplo funcional para desenvolvimento:

```env
# ========================================
# PROJETO
# ========================================
PROJECT_NAME=RISC Patrimônio
PROJECT_VERSION=1.0
API_URL_PREFIX=/api/v1

# ========================================
# BANCO DE DADOS POSTGRESQL
# ========================================
POSTGRES_USER=patrimonio_user
POSTGRES_PASSWORD=SenhaSegura@123
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=patrimonio_risc

# Se usar Docker Compose para a API também, use:
# POSTGRES_SERVER=db

# ========================================
# SEGURANÇA JWT
# ========================================
SECRET_KEY=sua-chave-secreta-muito-longa-e-segura-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# ========================================
# AMBIENTE
# ========================================
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# ========================================
# ARQUIVOS
# ========================================
UPLOAD_DIR=storage
MAX_UPLOAD_SIZE_MB=10
TEMPLATES_DIR=app/templates

# ========================================
# CORS
# ========================================
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]

# ========================================
# USUÁRIO ADMIN INICIAL
# ========================================
FIRST_SUPERUSER=admin@risc.unemat.br
FIRST_SUPERUSER_PASSWORD=Admin@123456

# ========================================
# EMAIL (opcional para desenvolvimento)
# ========================================
SMTP_TLS=true
SMTP_PORT=587
SMTP_HOST=smtp.gmail.com
SMTP_PASSWORD=
EMAILS_FROM_EMAIL=noreply@patrimonio.risc.br
EMAILS_FROM_NAME=Sistema Patrimônio RISC

# ========================================
# URLs
# ========================================
URL_TOKEN=http://localhost:8000/api/v1/login/access-token
```

> [!IMPORTANT]
> **Nunca commite o arquivo `.env` no Git!** Ele já está no `.gitignore`.

### 4.3 Gerar SECRET_KEY

Use Python para gerar uma chave segura:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copie o resultado e substitua no `SECRET_KEY`.

---

## 5. Configuração do Banco de Dados

### 5.1 Subir o PostgreSQL com Docker

O projeto inclui um `docker-compose.yml` que configura o PostgreSQL:

```bash
# Subir apenas o banco de dados
docker compose up -d db

# Verificar se está rodando
docker compose ps

# Verificar logs
docker compose logs db
```

### 5.2 Verificar Conexão

```bash
# Conectar ao PostgreSQL via Docker
docker compose exec db psql -U patrimonio_user -d patrimonio_risc

# No shell do psql, testar conexão:
\conninfo

# Sair
\q
```

### 5.3 Alternativa: PostgreSQL Instalado Localmente

Se preferir usar um PostgreSQL local (sem Docker):

```bash
# Fedora
sudo dnf install postgresql postgresql-server
sudo postgresql-setup --initdb
sudo systemctl enable --now postgresql

# Criar usuário e banco
sudo -u postgres psql
CREATE USER patrimonio_user WITH PASSWORD 'SenhaSegura@123';
CREATE DATABASE patrimonio_risc OWNER patrimonio_user;
GRANT ALL PRIVILEGES ON DATABASE patrimonio_risc TO patrimonio_user;
\q
```

---

## 6. Criação do Ambiente Virtual Python

### 6.1 Usando UV (Recomendado)

```bash
# Criar ambiente virtual
uv venv --python 3.12

# Ativar o ambiente virtual
source .venv/bin/activate

# Instalar dependências
uv sync

# Ou se preferir instalar via requirements.txt
uv pip install -r requirements.txt
```

### 6.2 Usando pip/venv (Alternativa)

```bash
# Criar ambiente virtual
python3.12 -m venv .venv

# Ativar
source .venv/bin/activate

# Atualizar pip
pip install --upgrade pip

# Instalar dependências
pip install -r requirements.txt
```

### 6.3 Verificar Instalação

```bash
# Verificar que FastAPI está instalado
python -c "import fastapi; print(f'FastAPI {fastapi.__version__}')"

# Verificar Alembic
alembic --version
```

---

## 7. Executando o Projeto

### 7.1 Desenvolvimento Local (Recomendado)

Com o ambiente virtual ativado e banco de dados rodando:

```bash
# Garantir que o banco está rodando
docker compose up -d db

# Executar migrações (ver seção 8)
alembic upgrade head

# Iniciar o servidor de desenvolvimento
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

O servidor estará disponível em:

- **API:** <http://localhost:8000>
- **Swagger (Docs):** <http://localhost:8000/docs>
- **ReDoc:** <http://localhost:8000/redoc>

### 7.2 Usando Docker Compose (API + BD)

Para subir tudo via Docker:

```bash
# Edite o .env e altere:
# POSTGRES_SERVER=db  (em vez de localhost)

# Subir todos os serviços
docker compose up --build

# Ou em segundo plano
docker compose up -d --build

# Verificar logs
docker compose logs -f api
```

---

## 8. Migrações com Alembic

O Alembic gerencia as alterações do schema do banco de dados.

### 8.1 Verificar Status das Migrações

```bash
# Ver migrações pendentes
alembic current

# Ver histórico
alembic history
```

### 8.2 Aplicar Migrações

```bash
# Aplicar todas as migrações pendentes
alembic upgrade head
```

### 8.3 Criar Nova Migração

Quando adicionar/modificar modelos:

```bash
# Gerar migração automaticamente
alembic revision --autogenerate -m "adiciona tabela departamentos"

# Revisar o arquivo gerado em alembic/versions/
# Depois aplicar
alembic upgrade head
```

### 8.4 Reverter Migração

```bash
# Reverter a última migração
alembic downgrade -1

# Reverter tudo
alembic downgrade base
```

---

## 9. Verificação Final

Execute este checklist para garantir que tudo está funcionando:

### 9.1 Checklist de Verificação

```bash
# 1. Verificar Docker
docker compose ps
# Deve mostrar 'db' como running (healthy)

# 2. Verificar PostgreSQL
docker compose exec db pg_isready -U patrimonio_user -d patrimonio_risc
# Deve retornar: accepting connections

# 3. Verificar ambiente Python
source .venv/bin/activate
python --version
# Deve ser 3.12+

# 4. Verificar dependências
python -c "import fastapi, sqlalchemy, alembic; print('OK')"

# 5. Verificar migrações
alembic current
# Deve mostrar a versão atual (head)

# 6. Iniciar servidor
uvicorn app.main:app --reload
# Deve iniciar sem erros

# 7. Acessar documentação
# Abra http://localhost:8000/docs no navegador
```

### 9.2 Teste de Health Check

No terminal ou navegador:

```bash
curl http://localhost:8000/docs
```

Deve retornar a interface Swagger da API.

---

## 10. Troubleshooting

### Erro: "Address already in use" (porta 5432)

```bash
# Verificar o que está usando a porta
sudo lsof -i :5432

# Se for outro PostgreSQL, pare-o ou mude a porta no .env
sudo systemctl stop postgresql

# Ou altere POSTGRES_PORT no .env para outra porta (ex: 5433)
```

### Erro: "Connection refused" ao conectar no banco

1. Verifique se o container está rodando:

   ```bash
   docker compose ps
   ```

2. Verifique se `POSTGRES_SERVER` está correto:
   - Use `localhost` se rodar a API localmente
   - Use `db` se rodar a API via Docker Compose

3. Verifique os logs do banco:

   ```bash
   docker compose logs db
   ```

### Erro: "ModuleNotFoundError"

```bash
# Certifique-se que o venv está ativado
source .venv/bin/activate

# Reinstale as dependências
uv sync
# ou
pip install -r requirements.txt
```

### Erro: Migrações Alembic

```bash
# Se as migrações estão inconsistentes
alembic stamp head  # Marca como atualizado
alembic upgrade head
```

### Erro: Permissão negada no Docker

```bash
# Adicione seu usuário ao grupo docker
sudo usermod -aG docker $USER

# Faça logout e login novamente
# Ou execute:
newgrp docker
```

---

## 📚 Próximos Passos

Após configurar o ambiente, você pode:

1. **Explorar a API:** Acesse <http://localhost:8000/docs>
2. **Rodar testes:** `pytest tests/`
3. **Iniciar desenvolvimento:** Siga o PRD e as tasks definidas

---

## 🆘 Suporte

Em caso de dúvidas:

- Consulte os logs: `docker compose logs`
- Verifique o `.env` está configurado corretamente
- Confirme que todas as dependências estão instaladas

---

*Documento gerado automaticamente para o projeto RISC Patrimônio.*
