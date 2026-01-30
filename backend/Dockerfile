# --- Estágio 1: O "Builder" ---
# Usamos a imagem 3.13.3 "slim" para instalar as dependências
FROM python:3.13.3-slim as builder

# Define o diretório de trabalho
WORKDIR /opt

# Cria um ambiente virtual
RUN python -m venv venv
# Ativa o ambiente virtual para os próximos comandos
ENV PATH="/opt/venv/bin:$PATH"

# Copia apenas o arquivo de requisitos primeiro (para cache do Docker)
COPY requirements.txt .

# Instala as dependências dentro do venv
# --no-cache-dir economiza espaço
RUN pip install --no-cache-dir -r requirements.txt

# --- Estágio 2: O "Final" ---
# Usamos a mesma base 3.13.3 slim para a imagem final
FROM python:3.13.3-slim

# Copia o ambiente virtual inteiro que foi "buildado" no estágio anterior
COPY --from=builder /opt/venv /opt/venv

# Ativa o ambiente virtual para a imagem final
ENV PATH="/opt/venv/bin:$PATH"

# Cria um usuário "appuser" não-root por motivos de segurança
RUN addgroup --system appgroup && adduser --system --group appuser
USER appuser

# Define o diretório de trabalho final
WORKDIR /app

# Copia o código da sua aplicação (assumindo que está na pasta ./app)
COPY ./app ./app

# Expõe a porta 8000 (porta padrão do Uvicorn)
EXPOSE 8000

# Comando para iniciar a API
# Mude "app.main:app" para o caminho do seu objeto FastAPI
# --host 0.0.0.0 é OBRIGATÓRIO para expor a porta para fora do container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

