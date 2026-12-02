"""API do sistema. Rodar a partir da pasta backend:  uvicorn api:app --reload"""
import csv
import io
import json
import logging
from pathlib import Path
from typing import Literal

import sympy as sp
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import modelo_matematico as modelo
from db import Analise, ReferenciaMercado, Sessao, obter_sessao
from schemas import Entradas, Importacao

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("api")

app = FastAPI(title="Faturamento mínimo de um jogo indie", version="1.0")

CAMPOS = list(Entradas.model_fields)  # nomes dos campos de entrada, na ordem do formulário
CAMPOS_REFERENCIA = [
    "id", "jogo", "tipo_fonte", "plataforma", "escopo", "periodo", "data_referencia",
    "equipe", "meses_desenvolvimento", "unidades", "valor", "moeda", "base_valor",
    "valor_min", "valor_max", "taxa_brl", "data_cotacao", "estimador", "confianca",
    "comparavel_com_modelo", "observacao", "fonte_nome", "fonte_url",
]
ARQUIVO_REFERENCIAS = Path(__file__).parent / "dados" / "referencias_mercado.json"

# Versão numérica da função objetivo, usada só para desenhar a curva do gráfico.
_rho = sp.lambdify((modelo.T, modelo.B, modelo.A, modelo.beta, modelo.k), modelo.rho)


@app.exception_handler(SQLAlchemyError)
def banco_indisponivel(request, erro):
    log.error("Falha no banco de dados: %s", erro)
    return JSONResponse(status_code=503, content={"detail": "Banco de dados indisponível. Tente novamente."})


# --------------------------------------------------------------------------------------
# Cálculo e serialização
# --------------------------------------------------------------------------------------
def calcular(e: Entradas) -> dict:
    """Chama o modelo e devolve o resultado pronto para virar JSON. Levanta ValueError
    se alguma restrição do modelo for violada."""
    r = modelo.analisar(e.n_devs, e.custo_dev, e.custos_fixos, e.custos_pontuais,
                        e.beta, e.k, e.taxa_plataforma, e.custo_pos, e.meses_pos, e.prazo)
    resultado = {nome: valor for nome, valor in r.items() if nome not in ("sens", "curva")}
    resultado["sensibilidade"] = {nome: {"derivada": d, "elasticidade": el} for nome, (d, el) in r["sens"].items()}
    resultado["curva_lucro_minimo"] = [{"t": t, "valor": v} for t, v in r["curva"]]
    resultado["curva_rho"] = [
        {"t": t, "rho": float(_rho(t, r["B"], r["A_tot"], e.beta, e.k))}
        for t in range(modelo.T_MIN, modelo.T_MAX + 1)
    ]
    return resultado


def item(a: Analise) -> dict:
    return {"id": a.id, "criado_em": a.criado_em.isoformat(), "entradas": a.entradas, "resultado": a.resultado}


def resumo(a: Analise) -> dict:
    r = a.resultado
    return {"id": a.id, "criado_em": a.criado_em.isoformat(), "entradas": a.entradas,
            "resumo": {"T_otimo": r["T_otimo"], "rho_plano": r["rho_plano"], "rho_otimo": r["rho_otimo"],
                       "R0_plano": r["R0_plano"], "excesso": r["excesso"]}}


# --------------------------------------------------------------------------------------
# Rotas
# --------------------------------------------------------------------------------------
@app.get("/api/saude")
def saude():
    try:
        with Sessao() as sessao:
            sessao.execute(text("SELECT 1"))
        return {"api": "ok", "banco": "ok"}
    except SQLAlchemyError as erro:
        log.error("Banco indisponível: %s", erro)
        return {"api": "ok", "banco": "erro"}


@app.get("/api/referencias")
def listar_referencias(db: Session = Depends(obter_sessao)):
    """Lista dados reportados e estimativas com proveniência e cenário-base para comparação."""
    arquivo = json.loads(ARQUIVO_REFERENCIAS.read_text(encoding="utf-8"))
    dados = [r.dados for r in db.scalars(select(ReferenciaMercado).order_by(ReferenciaMercado.id))]
    return {
        "descricao": arquivo["descricao"],
        "cotacao": arquivo["cotacao"],
        "dados": dados,
        "cenario_demo": calcular(Entradas()),
    }


@app.get("/api/referencias/exportar")
def exportar_referencias(formato: Literal["csv", "json"] = "csv", db: Session = Depends(obter_sessao)):
    """Baixa a base de referência já persistida no SQLite."""
    dados = [r.dados for r in db.scalars(select(ReferenciaMercado).order_by(ReferenciaMercado.id))]
    if formato == "json":
        conteudo = json.dumps({"cotacao": json.loads(ARQUIVO_REFERENCIAS.read_text(encoding="utf-8"))["cotacao"],
                               "dados": dados}, ensure_ascii=False, indent=2)
        tipo = "application/json"
    else:
        saida = io.StringIO()
        escritor = csv.DictWriter(saida, fieldnames=CAMPOS_REFERENCIA, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(dados)
        conteudo, tipo = saida.getvalue(), "text/csv"
    return Response(conteudo, media_type=tipo,
                    headers={"Content-Disposition": f'attachment; filename="referencias_mercado.{formato}"'})


@app.post("/api/analises", status_code=201)
def criar(entradas: Entradas, db: Session = Depends(obter_sessao)):
    try:
        resultado = calcular(entradas)
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))
    analise = Analise(entradas=entradas.model_dump(), resultado=resultado)
    db.add(analise)
    db.commit()
    db.refresh(analise)
    log.info("Análise %s criada (T*=%.2f)", analise.id, resultado["T_otimo"])
    return item(analise)


@app.get("/api/analises")
def listar(db: Session = Depends(obter_sessao)):
    return [resumo(a) for a in db.scalars(select(Analise).order_by(Analise.id.desc()))]


# As rotas fixas (exportar, importar) vêm antes de /{analise_id} para não serem confundidas com um id.
@app.get("/api/analises/exportar")
def exportar(formato: Literal["csv", "json"] = "csv", db: Session = Depends(obter_sessao)):
    analises = list(db.scalars(select(Analise).order_by(Analise.id)))
    if formato == "json":
        conteudo = json.dumps([item(a) for a in analises], ensure_ascii=False, indent=2)
        tipo = "application/json"
    else:
        saida = io.StringIO()
        escritor = csv.DictWriter(saida, fieldnames=["id", "criado_em", *CAMPOS, "T_otimo", "rho_otimo", "rho_plano"])
        escritor.writeheader()
        for a in analises:
            escritor.writerow({"id": a.id, "criado_em": a.criado_em.isoformat(), **a.entradas,
                               "T_otimo": a.resultado["T_otimo"], "rho_otimo": a.resultado["rho_otimo"],
                               "rho_plano": a.resultado["rho_plano"]})
        conteudo, tipo = saida.getvalue(), "text/csv"
    log.info("Exportadas %s análises em %s", len(analises), formato)
    return Response(conteudo, media_type=tipo,
                    headers={"Content-Disposition": f'attachment; filename="analises.{formato}"'})


@app.post("/api/analises/importar")
def importar(dados: Importacao, db: Session = Depends(obter_sessao)):
    """Cada linha vira uma nova análise: o modelo recalcula o resultado a partir das entradas."""
    try:
        if dados.formato == "json":
            brutos = json.loads(dados.conteudo)
            linhas = [b.get("entradas", b) for b in brutos]  # aceita lista de entradas ou o arquivo exportado
        else:
            linhas = list(csv.DictReader(io.StringIO(dados.conteudo)))
    except (ValueError, AttributeError, TypeError) as erro:
        log.warning("Arquivo de importação malformado: %s", erro)
        raise HTTPException(status_code=422, detail="Arquivo malformado. Use um arquivo exportado por este sistema.")

    importadas, erros = 0, []
    for numero, linha in enumerate(linhas, start=1):
        try:
            valores = {c: linha[c] for c in CAMPOS if linha.get(c) not in (None, "")}
            entradas = Entradas(**valores)
            db.add(Analise(entradas=entradas.model_dump(), resultado=calcular(entradas)))
            importadas += 1
        except (ValidationError, ValueError, TypeError) as erro:
            erros.append({"linha": numero, "erro": str(erro).splitlines()[0]})
    db.commit()
    log.info("Importadas %s análises (%s com erro)", importadas, len(erros))
    return {"importadas": importadas, "erros": erros}


@app.get("/api/analises/{analise_id}")
def obter(analise_id: int, db: Session = Depends(obter_sessao)):
    analise = db.get(Analise, analise_id)
    if analise is None:
        raise HTTPException(status_code=404, detail="Análise não encontrada.")
    return item(analise)


@app.delete("/api/analises/{analise_id}", status_code=204)
def excluir(analise_id: int, db: Session = Depends(obter_sessao)):
    analise = db.get(Analise, analise_id)
    if analise is None:
        raise HTTPException(status_code=404, detail="Análise não encontrada.")
    db.delete(analise)
    db.commit()
    log.info("Análise %s excluída", analise_id)
