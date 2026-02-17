"""Gerador de código de patrimônio no formato RISC-YYYY-XXXX (PRD RN-PAT-002)"""

from datetime import datetime

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Patrimonios


def gerar_codigo_patrimonio() -> str:
    """Gera código único no formato RISC-YYYY-XXXX.

    Busca o último código do ano atual no banco e incrementa o sequencial.

    Returns:
        str: Código no formato RISC-YYYY-XXXX (ex: RISC-2026-0001)
    """
    ano_atual = datetime.now().year
    prefixo = f"RISC-{ano_atual}-"

    session = SessionLocal()
    try:
        result = session.execute(
            select(func.max(Patrimonios.codigo_patrimonio)).where(
                Patrimonios.codigo_patrimonio.like(f"{prefixo}%")
            )
        )
        ultimo_codigo = result.scalar_one_or_none()

        if ultimo_codigo:
            sequencial = int(ultimo_codigo.split("-")[-1]) + 1
        else:
            sequencial = 1

        return f"{prefixo}{sequencial:04d}"
    finally:
        session.close()
