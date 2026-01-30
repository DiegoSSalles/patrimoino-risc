#!/bin/bash

echo "========================================="
echo "  TESTE DE CONFIGURAÇÃO DO ALEMBIC"
echo "========================================="
echo ""

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Verificar se .env existe
echo "1. Verificando arquivo .env..."
if [ -f .env ]; then
    echo -e "${GREEN}✓ Arquivo .env encontrado${NC}"
else
    echo -e "${RED}✗ Arquivo .env NÃO encontrado!${NC}"
    exit 1
fi

# 2. Verificar variáveis do PostgreSQL
echo ""
echo "2. Verificando variáveis do PostgreSQL no .env..."
grep "POSTGRES_" .env

# 3. Verificar se Docker está rodando
echo ""
echo "3. Verificando se Docker está ativo..."
if systemctl is-active --quiet docker; then
    echo -e "${GREEN}✓ Docker está rodando${NC}"
else
    echo -e "${RED}✗ Docker NÃO está rodando!${NC}"
    echo "Execute: sudo systemctl start docker"
    exit 1
fi

# 4. Verificar containers
echo ""
echo "4. Verificando containers Docker..."
docker compose ps

# 5. Tentar subir o PostgreSQL
echo ""
echo "5. Subindo PostgreSQL..."
docker compose up -d db

# 6. Aguardar banco estar pronto
echo ""
echo "6. Aguardando PostgreSQL inicializar (10s)..."
sleep 10

# 7. Verificar se o PostgreSQL está acessível
echo ""
echo "7. Testando conexão com PostgreSQL..."
docker compose exec -T db pg_isready -U patrimonio_user -d patrimonio_risc

# 8. Testar importação dos models
echo ""
echo "8. Testando importação dos models Python..."
python3.12 -c "from app.models import Users, Roles, UserRoles; print('✓ Imports OK!')" 2>&1

# 9. Testar Alembic
echo ""
echo "9. Verificando Alembic..."
alembic current 2>&1

echo ""
echo "========================================="
echo "  TESTE CONCLUÍDO"
echo "========================================="
