#!/bin/bash

# Script de Verificação do Ambiente de Desenvolvimento
# RISC Patrimônio Backend
# Data: 2026-02-03

set -e

echo "🔍 Verificação do Ambiente de Desenvolvimento - RISC Patrimônio"
echo "================================================================"
echo ""

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para verificar comando
check_command() {
    local cmd=$1
    local version_flag=$2
    local name=$3
    
    echo -n "Verificando $name... "
    if command -v $cmd &> /dev/null; then
        version=$($cmd $version_flag 2>&1 | head -n 1)
        echo -e "${GREEN}✅ OK${NC} ($version)"
        return 0
    else
        echo -e "${RED}❌ NÃO INSTALADO${NC}"
        return 1
    fi
}

# Verificar pré-requisitos
echo "📋 Pré-requisitos"
echo "-----------------"
check_command "git" "--version" "Git"
check_command "docker" "--version" "Docker"
check_command "docker" "compose version" "Docker Compose"
check_command "python3.12" "--version" "Python 3.12"
echo ""

# Verificar permissões Docker
echo "🔐 Permissões Docker"
echo "-------------------"
if groups | grep -q docker; then
    echo -e "${GREEN}✅ Usuário pertence ao grupo docker${NC}"
else
    echo -e "${YELLOW}⚠️  Usuário NÃO pertence ao grupo docker${NC}"
    echo "   Execute: sudo usermod -aG docker \$USER && newgrp docker"
fi
echo ""

# Verificar estrutura do projeto
echo "📂 Estrutura do Projeto"
echo "----------------------"
if [ -f "pyproject.toml" ]; then
    echo -e "${GREEN}✅ pyproject.toml encontrado${NC}"
else
    echo -e "${RED}❌ pyproject.toml NÃO encontrado${NC}"
fi

if [ -f ".env" ]; then
    echo -e "${GREEN}✅ .env encontrado${NC}"
else
    echo -e "${RED}❌ .env NÃO encontrado${NC}"
    echo "   Execute: cp .env_example .env"
fi

if [ -d "app" ]; then
    echo -e "${GREEN}✅ Diretório app/ encontrado${NC}"
else
    echo -e "${RED}❌ Diretório app/ NÃO encontrado${NC}"
fi

if [ -d "alembic" ]; then
    echo -e "${GREEN}✅ Diretório alembic/ encontrado${NC}"
else
    echo -e "${RED}❌ Diretório alembic/ NÃO encontrado${NC}"
fi
echo ""

# Verificar Docker Compose
echo "🐳 Docker Compose"
echo "-----------------"
if docker compose ps &> /dev/null; then
    db_status=$(docker compose ps db --format "{{.Status}}" 2>/dev/null || echo "não rodando")
    if [[ $db_status == *"Up"* ]] && [[ $db_status == *"healthy"* ]]; then
        echo -e "${GREEN}✅ Container 'db' rodando e saudável${NC}"
        echo "   Status: $db_status"
    elif [[ $db_status == *"Up"* ]]; then
        echo -e "${YELLOW}⚠️  Container 'db' rodando mas não saudável${NC}"
        echo "   Status: $db_status"
    else
        echo -e "${YELLOW}⚠️  Container 'db' não está rodando${NC}"
        echo "   Execute: docker compose up -d db"
    fi
else
    echo -e "${YELLOW}⚠️  Docker Compose não está rodando${NC}"
    echo "   Execute: docker compose up -d db"
fi
echo ""

# Verificar ambiente virtual
echo "🐍 Ambiente Virtual Python"
echo "--------------------------"
if [ -d ".venv" ]; then
    echo -e "${GREEN}✅ Diretório .venv encontrado${NC}"
    
    if [ -n "$VIRTUAL_ENV" ]; then
        echo -e "${GREEN}✅ Ambiente virtual ATIVADO${NC}"
        echo "   Path: $VIRTUAL_ENV"
        
        # Verificar dependências
        echo ""
        echo "📦 Dependências"
        echo "--------------"
        python -c "import fastapi" 2>/dev/null && echo -e "${GREEN}✅ FastAPI instalado${NC}" || echo -e "${RED}❌ FastAPI NÃO instalado${NC}"
        python -c "import sqlalchemy" 2>/dev/null && echo -e "${GREEN}✅ SQLAlchemy instalado${NC}" || echo -e "${RED}❌ SQLAlchemy NÃO instalado${NC}"
        python -c "import alembic" 2>/dev/null && echo -e "${GREEN}✅ Alembic instalado${NC}" || echo -e "${RED}❌ Alembic NÃO instalado${NC}"
        python -c "import pydantic" 2>/dev/null && echo -e "${GREEN}✅ Pydantic instalado${NC}" || echo -e "${RED}❌ Pydantic NÃO instalado${NC}"
    else
        echo -e "${YELLOW}⚠️  Ambiente virtual NÃO ATIVADO${NC}"
        echo "   Execute: source .venv/bin/activate"
    fi
else
    echo -e "${YELLOW}⚠️  Diretório .venv NÃO encontrado${NC}"
    echo "   Execute: uv venv --python 3.12 OU python3.12 -m venv .venv"
fi
echo ""

# Verificar Alembic (só se venv estiver ativo)
if [ -n "$VIRTUAL_ENV" ]; then
    echo "🔄 Alembic"
    echo "---------"
    if command -v alembic &> /dev/null; then
        current=$(alembic current 2>&1 | grep -oP '\w{12}' | head -n 1 || echo "nenhuma")
        if [ "$current" != "nenhuma" ]; then
            echo -e "${GREEN}✅ Migrações aplicadas${NC}"
            echo "   Versão atual: $current"
        else
            echo -e "${YELLOW}⚠️  Nenhuma migração aplicada${NC}"
            echo "   Execute: alembic upgrade head"
        fi
    else
        echo -e "${RED}❌ Alembic NÃO encontrado${NC}"
    fi
    echo ""
fi

# Resumo final
echo ""
echo "================================================================"
echo "📊 Resumo"
echo "================================================================"
echo ""
echo "Se todas as verificações passaram, você está pronto para:"
echo "  1. Ativar o ambiente virtual: source .venv/bin/activate"
echo "  2. Subir o banco de dados: docker compose up -d db"
echo "  3. Aplicar migrações: alembic upgrade head"
echo "  4. Iniciar servidor: uvicorn app.main:app --reload"
echo ""
echo "Documentação: SETUP_QUICKSTART.md"
echo "Checklist: setup_checklist.md (artifacts)"
echo ""
