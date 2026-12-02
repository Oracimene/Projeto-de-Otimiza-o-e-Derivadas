"""Formato dos dados que entram na API. Os limites repetem as restrições do modelo."""
from typing import Literal

from pydantic import BaseModel, Field

from modelo_matematico import T_MAX, T_MIN


class Entradas(BaseModel):
    n_devs: int = Field(3, ge=3, le=10, description="Número de desenvolvedores (N)")
    custo_dev: float = Field(6000, gt=0, description="Custo mensal por dev, em R$ (s)")
    custos_fixos: float = Field(3000, ge=0, description="Custos fixos mensais, em R$ (F)")
    custos_pontuais: float = Field(120000, ge=0, description="Arte, música e licenças, em R$ (A)")
    beta: float = Field(0.05, gt=0, description="Saturação da qualidade, em 1/mês")
    k: float = Field(0.10, gt=0, description="Decaimento da receita, em 1/mês")
    taxa_plataforma: float = Field(0.30, ge=0, lt=1, description="Taxa da plataforma (f)")
    custo_pos: float = Field(0, ge=0, description="Custo mensal pós-lançamento, em R$ (B_pos)")
    meses_pos: float = Field(0, ge=0, description="Meses de custo pós-lançamento (D)")
    prazo: float = Field(36, ge=T_MIN, le=T_MAX, description="Prazo planejado, em meses (T)")


class Importacao(BaseModel):
    formato: Literal["csv", "json"]
    conteudo: str
