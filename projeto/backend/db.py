"""Banco SQLite: análises do modelo e base curada de referências de mercado."""
import os
import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import JSON, DateTime, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool

# O arquivo é criado automaticamente na pasta de onde a API é iniciada.
# Para usar outro arquivo SQLite, defina DATABASE_URL com outra URL SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./analises.db")
if not DATABASE_URL.startswith("sqlite"):
    raise ValueError("DATABASE_URL deve apontar para um banco SQLite.")

if DATABASE_URL in ("sqlite://", "sqlite:///:memory:"):
    # Mantém uma única conexão para que o SQLite em memória sobreviva entre sessões.
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

Sessao = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class Analise(Base):
    __tablename__ = "analises"

    id: Mapped[int] = mapped_column(primary_key=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    entradas: Mapped[dict] = mapped_column(JSON)    # parâmetros digitados pela persona
    resultado: Mapped[dict] = mapped_column(JSON)   # tudo o que o modelo devolveu


class ReferenciaMercado(Base):
    """Observação de mercado com proveniência, período e natureza do valor."""
    __tablename__ = "referencias_mercado"

    id: Mapped[str] = mapped_column(primary_key=True)
    dados: Mapped[dict] = mapped_column(JSON)


_tabelas_criadas = False


def criar_tabelas() -> None:
    """Cria tabelas e adiciona a base de demonstração sem duplicar registros."""
    global _tabelas_criadas
    if not _tabelas_criadas:
        Base.metadata.create_all(engine)
        arquivo = Path(__file__).parent / "dados" / "referencias_mercado.json"
        if arquivo.exists():
            conteudo = json.loads(arquivo.read_text(encoding="utf-8"))
            with Sessao() as sessao:
                for registro in conteudo["dados"]:
                    existente = sessao.get(ReferenciaMercado, registro["id"])
                    if existente is None:
                        sessao.add(ReferenciaMercado(id=registro["id"], dados=registro))
                    elif existente.dados != registro:
                        # Atualiza somente a base de referência; análises antigas são preservadas.
                        existente.dados = registro
                sessao.commit()
        _tabelas_criadas = True


def obter_sessao():
    criar_tabelas()
    with Sessao() as sessao:
        yield sessao
