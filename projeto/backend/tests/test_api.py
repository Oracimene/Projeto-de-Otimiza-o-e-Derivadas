"""Testes da API. Rodar na pasta backend:  pytest
Usam SQLite em memória e os cenários da colinha do modelo."""
import json
import os

os.environ["DATABASE_URL"] = "sqlite://"  # antes de importar a API

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from api import app  # noqa: E402
from db import Base, engine  # noqa: E402


@pytest.fixture(autouse=True)
def banco_limpo():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@pytest.fixture()
def cliente():
    with TestClient(app) as c:
        yield c


# Entradas que diferem do padrão -> (T* no domínio, rho_min(T*), rho_min(plano), R0 mínimo do plano, excesso)
CENARIOS = [
    ({}, 13.43, 82204.90, 104947.75, 87600.00, 0.277),
    ({"n_devs": 5, "prazo": 24}, 10.96, 114170.55, 130508.36, 91200.00, 0.143),
    ({"n_devs": 10, "custo_dev": 6500, "custos_fixos": 8000, "custos_pontuais": 300000, "beta": 0.04, "prazo": 48},
     13.09, 308027.74, 445750.06, 380400.00, 0.447),
    ({"beta": 0.02}, 22.14, 163498.68, 170677.81, 87600.00, 0.044),
    ({"custo_pos": 10000, "meses_pos": 12}, 18.16, 104137.98, 119324.15, 99600.00, 0.146),
    ({"custos_pontuais": 10000, "beta": 0.10, "prazo": 12}, 6.00, 30142.62, 37492.53, 26200.00, 0.244),
    ({"custos_pontuais": 3000000, "beta": 0.01, "prazo": 60}, 120.00, 789919.04, 944173.29, 426000.00, 0.195),
]


@pytest.mark.parametrize("entradas, t_otimo, rho_otimo, rho_plano, r0_plano, excesso", CENARIOS)
def test_cenarios_do_modelo(cliente, entradas, t_otimo, rho_otimo, rho_plano, r0_plano, excesso):
    resposta = cliente.post("/api/analises", json=entradas)
    assert resposta.status_code == 201
    r = resposta.json()["resultado"]
    assert r["T_otimo"] == pytest.approx(t_otimo, rel=1e-3)
    assert r["rho_otimo"] == pytest.approx(rho_otimo, rel=1e-3)
    assert r["rho_plano"] == pytest.approx(rho_plano, rel=1e-3)
    assert r["R0_plano"] == pytest.approx(r0_plano, rel=1e-3)
    assert r["excesso"] == pytest.approx(excesso, abs=2e-3)


def test_resultado_traz_curvas_e_sensibilidade(cliente):
    r = cliente.post("/api/analises", json={}).json()["resultado"]
    assert len(r["curva_rho"]) == 115
    assert r["curva_rho"][0]["t"] == 6 and r["curva_rho"][-1]["t"] == 120
    assert r["curva_lucro_minimo"][-1]["valor"] == pytest.approx(876000)
    assert set(r["sensibilidade"]) == {"beta", "A", "s", "N", "F"}
    assert r["g2_otimo"] > 0 and r["g2_min"] > 0


@pytest.mark.parametrize("entradas", [
    {"n_devs": 2}, {"n_devs": 11}, {"beta": 0}, {"k": -0.1},
    {"taxa_plataforma": 1}, {"custo_dev": 0}, {"prazo": 3}, {"prazo": "abc"},
])
def test_entradas_invalidas_dao_422(cliente, entradas):
    assert cliente.post("/api/analises", json=entradas).status_code == 422


def test_crud(cliente):
    criada = cliente.post("/api/analises", json={}).json()
    assert cliente.get(f"/api/analises/{criada['id']}").json()["entradas"]["n_devs"] == 3
    lista = cliente.get("/api/analises").json()
    assert len(lista) == 1 and lista[0]["resumo"]["T_otimo"] == pytest.approx(13.43, rel=1e-3)
    assert cliente.delete(f"/api/analises/{criada['id']}").status_code == 204
    assert cliente.get(f"/api/analises/{criada['id']}").status_code == 404
    assert cliente.delete("/api/analises/999").status_code == 404


def test_saude(cliente):
    assert cliente.get("/api/saude").json() == {"api": "ok", "banco": "ok"}


def test_exportar_e_importar_csv(cliente):
    cliente.post("/api/analises", json={})
    cliente.post("/api/analises", json={"n_devs": 5, "prazo": 24})
    csv_texto = cliente.get("/api/analises/exportar?formato=csv").text
    assert csv_texto.splitlines()[0].startswith("id,criado_em,n_devs")
    r = cliente.post("/api/analises/importar", json={"formato": "csv", "conteudo": csv_texto}).json()
    assert r == {"importadas": 2, "erros": []}
    assert len(cliente.get("/api/analises").json()) == 4


def test_exportar_e_importar_json(cliente):
    cliente.post("/api/analises", json={"beta": 0.02})
    conteudo = cliente.get("/api/analises/exportar?formato=json").text
    assert json.loads(conteudo)[0]["entradas"]["beta"] == 0.02
    r = cliente.post("/api/analises/importar", json={"formato": "json", "conteudo": conteudo}).json()
    assert r["importadas"] == 1


def test_importar_linha_invalida_e_arquivo_malformado(cliente):
    csv_texto = "n_devs,beta\n3,0.05\n2,0.05\n"
    r = cliente.post("/api/analises/importar", json={"formato": "csv", "conteudo": csv_texto}).json()
    assert r["importadas"] == 1 and r["erros"][0]["linha"] == 2
    ruim = cliente.post("/api/analises/importar", json={"formato": "json", "conteudo": "{não é json"})
    assert ruim.status_code == 422
