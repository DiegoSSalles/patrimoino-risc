# 🚀 Guia Rápido de Configuração - RISC Patrimônio Backend

**Data:** 2026-02-03  
**Versão Projeto:** 1.0  
**Python:** 3.12+

---

## 📌 Pré-Requisitos

Antes de começar, certifique-se de ter instalado:

```bash
# Verificar instalações
git --version          # Deve ser 2.x+
docker --version       # Deve ser 24.x+
docker compose version # Deve ser 2.x+
python3.12 --version   # Deve ser 3.12+
```

### 🔧 Instalação Rápida (Fedora)

```bash
# Instalar todas as dependências
sudo dnf install -y git docker docker-compose-plugin python3.12 python3.12-devel

# Iniciar Docker
sudo systemctl enable --now docker
sudo usermod -aG docker $USER

# IMPORTANTE: Faça logout/login para aplicar permissões do Docker
newgrp docker
```

---

## ✅ Passo 1: Verificar Estrutura do Projeto

Você já deve estar na pasta do projeto:

```bash
cd /home/sales/Documentos/PATRIMONIO-RISC/backend
pwd  # Deve mostrar: /home/sales/Documentos/PATRIMONIO-RISC/backend
```

**Estrutura atual do projeto:**

```
backend/
├── app/
│   ├── api/         # Endpoints e services
│   ├── auth/        # JWT e autenticação
│   ├── core/        # Configurações
│   ├── db/          # Database session
│   ├── models/      # SQLAlchemy models
│   ├── schema/      # Pydantic schemas
│   ├── util/        # Utilitários
│   └── main.py      # Entry point
├── alembic/         # Database migrations
├── tests/           # Tests
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml   # UV dependencies
├── requirements.txt # pip fallback
├── .env             # Suas variáveis (já configurado)
└── .env_example     # Template
```

---

## ✅ Passo 2: Configurar Variáveis de Ambiente

Você já tem um arquivo `.env` configurado! Vamos apenas verificar:

```bash
# Verificar se o arquivo existe
ls -la .env

# Ver conteúdo (primeiras linhas)
head -n 10 .env
```

**As variáveis críticas já estão configuradas:**

- ✅ `POSTGRES_USER=patrimonio_user`
- ✅ `POSTGRES_PASSWORD=***` (já definida)
- ✅ `POSTGRES_SERVER=localhost`
- ✅ `SECRET_KEY=***` (já gerada)
- ✅ `FIRST_SUPERUSER=admin@risc.unemat.br`

**Não precisa fazer nada nesta etapa!** ✨

---

## ✅ Passo 3: Subir o Banco de Dados (PostgreSQL)

```bash
# Limpar containers antigos (se existirem)
docker compose down -v

# Subir APENAS o banco de dados
docker compose up -d db

# Aguardar o banco ficar saudável (isso pode levar ~10 segundos)
docker compose ps

# Verificar logs do banco
docker compose logs db
```

**Saída esperada:**

```
NAME            IMAGE                  STATUS
backend-db-1    postgres:15-alpine    Up X seconds (healthy)
```

### 🔍 Testar Conexão do Banco

```bash
# Conectar ao PostgreSQL
docker compose exec db psql -U patrimonio_user -d patrimonio_risc

# Dentro do psql, execute:
\conninfo
# Deve mostrar: You are connected to database "patrimonio_risc" as user "patrimonio_user"

# Listar databases
\l

# Sair
\q
```

---

## ✅ Passo 4: Criar Ambiente Virtual Python

### Opção A: Usando UV (Recomendado - Mais Rápido)

```bash
# Instalar UV (se ainda não tiver)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verificar instalação
uv --version

# Criar ambiente virtual com Python 3.12
uv venv --python 3.12

# Ativar ambiente virtual
source .venv/bin/activate

# Instalar dependências do pyproject.toml
uv sync

# Verificar instalação
python --version
python -c "import fastapi; print(f'FastAPI instalado: {fastapi.__version__}')"
```

### Opção B: Usando pip/venv (Tradicional)

```bash
# Criar ambiente virtual
python3.12 -m venv .venv

# Ativar
source .venv/bin/activate

# Atualizar pip
pip install --upgrade pip

# Instalar dependências
pip install -r requirements.txt

# Verificar
python -c "import fastapi; print('OK')"
```

> **Nota:** Você já tem um `.venv/` no projeto, então pode apenas ativá-lo se preferir:
>
> ```bash
> source .venv/bin/activate
> ```

---

## ✅ Passo 5: Configurar Alembic (Migrações)

```bash
# Com o ambiente virtual ATIVADO

# Verificar configuração do Alembic
cat alembic.ini | grep sqlalchemy.url

# Verificar status das migrações
alembic current

# Ver histórico de migrações
alembic history --verbose

# Aplicar todas as migrações pendentes
alembic upgrade head
```

**Se houver migrações pendentes:** A saída mostrará tabelas sendo criadas.

**Se já estiver atualizado:** Mostrará `INFO [alembic.runtime.migration] Running upgrade -> head`

### 🔍 Verificar Tabelas Criadas

```bash
# Conectar ao banco
docker compose exec db psql -U patrimonio_user -d patrimonio_risc

# Listar tabelas
\dt

# Descrever tabela usuarios (exemplo)
\d usuarios

# Sair
\q
```

---

## ✅ Passo 6: Executar o Servidor de Desenvolvimento

```bash
# Certifique-se que:
# 1. O ambiente virtual está ATIVADO
# 2. O banco de dados está RODANDO
# 3. As migrações foram APLICADAS

# Iniciar servidor FastAPI com hot-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Saída esperada:**

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXXX] using StatReload
INFO:     Started server process [XXXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 🌐 Acessar a API

Abra seu navegador em:

- **Documentação Swagger:** <http://localhost:8000/docs>
- **ReDoc:** <http://localhost:8000/redoc>
- **Health Check:** <http://localhost:8000/> (ou endpoint raiz configurado)

---

## ✅ Passo 7: Verificação Final (Checklist)

Execute este checklist para confirmar que tudo está funcionando:

```bash
# 1. Docker está rodando?
docker compose ps
# Deve mostrar 'db' como 'Up' e '(healthy)'

# 2. Ambiente virtual ativado?
which python
# Deve apontar para .venv/bin/python

# 3. Dependências instaladas?
python -c "import fastapi, sqlalchemy, alembic, pydantic; print('✅ Todas as dependências OK')"

# 4. Migrações aplicadas?
alembic current
# Deve mostrar uma hash (ex: 3d45a2b91c8f)

# 5. Servidor responde?
curl -I http://localhost:8000/docs
# Deve retornar HTTP/1.1 200 OK
```

---

## 🧪 Passo 8: Rodar Testes (Opcional)

```bash
# Com ambiente virtual ativado

# Rodar todos os testes
pytest tests/ -v

# Rodar com cobertura
pytest tests/ --cov=app --cov-report=html

# Ver relatório de cobertura
xdg-open htmlcov/index.html
```

---

## 🎯 Próximos Passos (Desenvolvimento)

Agora que seu ambiente está configurado, você pode:

### 1. **Criar Primeira Migração** (se necessário)

```bash
# Após criar/modificar models
alembic revision --autogenerate -m "descrição da mudança"

# Revisar arquivo gerado
ls -l alembic/versions/

# Aplicar
alembic upgrade head
```

### 2. **Seguir o PRD**

Consulte o PRD e a lista de tasks para implementar funcionalidades:

- [ ] Módulo de Departamentos
- [ ] Cadastro de Usuários Multi-Step
- [ ] Gestão de Unidades
- [ ] Gestão de Patrimônios

### 3. **Desenvolvimento Iterativo**

```bash
# Terminal 1: Servidor com hot-reload
uvicorn app.main:app --reload

# Terminal 2: Editor de código
code .

# Terminal 3: Testes contínuos
pytest tests/ --watch
```

---

## 🐛 Troubleshooting

### Erro: "Port 5432 already in use"

```bash
# Verificar o que está usando a porta
sudo lsof -i :5432

# Se for outro PostgreSQL local
sudo systemctl stop postgresql

# Ou mude a porta no .env
# POSTGRES_PORT=5433
```

### Erro: "Permission denied" no Docker

```bash
# Adicionar usuário ao grupo docker
sudo usermod -aG docker $USER

# Aplicar mudanças SEM fazer logout
newgrp docker

# Testar
docker ps
```

### Erro: "ModuleNotFoundError: No module named 'fastapi'"

```bash
# Verificar se o venv está ativado
source .venv/bin/activate

# Reinstalar dependências
uv sync
# ou
pip install -r requirements.txt
```

### Erro: Migrações inconsistentes

```bash
# Ver status
alembic current

# Forçar mark como head (use com cuidado!)
alembic stamp head

# Reaplica migrações
alembic upgrade head
```

### Servidor não inicia: "DATABASE_URL not found"

```bash
# Verificar se .env existe e está correto
cat .env | grep POSTGRES

# Garantir que está no diretório correto
pwd  # Deve ser /home/sales/Documentos/PATRIMONIO-RISC/backend

# Reiniciar container do banco
docker compose restart db
```

---

## 📊 Comandos Úteis do Dia-a-Dia

```bash
# ========== DOCKER ==========
docker compose up -d db          # Subir banco
docker compose down              # Parar tudo
docker compose logs -f db        # Ver logs do banco
docker compose exec db psql -U patrimonio_user -d patrimonio_risc  # Conectar ao DB

# ========== PYTHON/VENV ==========
source .venv/bin/activate        # Ativar venv
deactivate                       # Desativar venv
which python                     # Ver qual Python está sendo usado

# ========== ALEMBIC ==========
alembic current                  # Ver migração atual
alembic history                  # Ver histórico
alembic upgrade head             # Aplicar migrações
alembic downgrade -1             # Reverter última migração
alembic revision --autogenerate -m "msg"  # Criar migração

# ========== FASTAPI ==========
uvicorn app.main:app --reload    # Iniciar servidor dev
uvicorn app.main:app --reload --log-level debug  # Com logs detalhados

# ========== TESTES ==========
pytest tests/ -v                 # Rodar testes
pytest tests/ -k "test_usuario"  # Rodar testes específicos
pytest tests/ --pdb              # Debug em falhas
```

---

## 📚 Documentação de Referência

- **FastAPI:** <https://fastapi.tiangolo.com/>
- **SQLAlchemy:** <https://docs.sqlalchemy.org/>
- **Alembic:** <https://alembic.sqlalchemy.org/>
- **Pydantic:** <https://docs.pydantic.dev/>
- **UV:** <https://docs.astral.sh/uv/>

---

## ✅ Checklist Final de Configuração

Marque conforme for completando:

- [ ] Git instalado e configurado
- [ ] Docker rodando sem erros
- [ ] Banco PostgreSQL saudável (`docker compose ps`)
- [ ] Ambiente virtual Python criado e ativado
- [ ] Dependências instaladas (FastAPI, SQLAlchemy, etc.)
- [ ] Arquivo `.env` configurado corretamente
- [ ] Migrações Alembic aplicadas (`alembic upgrade head`)
- [ ] Servidor FastAPI iniciando sem erros
- [ ] Documentação Swagger acessível em <http://localhost:8000/docs>
- [ ] Testes rodando com sucesso (opcional)

---

**Seu ambiente está pronto! 🎉**

Agora você pode começar a implementar as funcionalidades definidas no PRD.
