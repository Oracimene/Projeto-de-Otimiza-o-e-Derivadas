"""Atualiza JSON, CSV e somente as linhas de referências no SQLite existente."""
import csv
import json
import shutil
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "backend" / "dados"
DB = ROOT / "backend" / "analises.db"
FRONTEND_PUBLIC = ROOT / "frontend" / "public"


def main():
    json_path = DATA / "referencias_mercado.json"
    base = json.loads(json_path.read_text(encoding="utf-8"))
    base["cotacao"]["url"] = (
        "https://dadosabertos.bcb.gov.br/dataset/"
        "taxas-de-cambio-todos-os-boletins-diarios"
    )

    for row in base["dados"]:
        if row["id"] == "starcom-real-2020":
            row.update(
                periodo="Acumulado: pouco menos de 4 meses após o lançamento completo",
                data_referencia="2020-04-10",
                unidades=24000,
                valor=400000,
                comparavel_com_modelo=False,
            )
            row["observacao"] = (
                "O postmortem informa cerca de US$ 400 mil e 24 mil cópias; "
                "chama de gross o valor recebido pela Valve antes da parte do estúdio. "
                "Janela de quase 4 meses após o lançamento completo, não a vida útil."
            )
        elif row["id"] == "mixolumia-estimativa":
            row.update(
                periodo="Acumulado estimado até 01 dez 2026",
                data_referencia="2026-12-01",
                unidades=3580,
                valor=28600,
                confianca="média (estimativa de terceiro)",
            )
            row["estimador"] = (
                "Raijin; estimativa de cópias e receita Steam a partir de sinais públicos"
            )
            row["observacao"] = (
                "Estimativa de vida útil publicada em 01/12/2026; o site informa "
                "cerca de 3,58 mil cópias e US$ 28,6 mil de receita bruta estimada "
                "(confiança média)."
            )
        elif row["id"] == "dead-in-bermuda-real-5m":
            row["comparavel_com_modelo"] = False
            row["observacao"] = (
                "O estúdio informou cerca de € 100 mil em vendas brutas agregadas "
                "de PC/Mac nos primeiros cinco meses. Recebeu menos de 50% após "
                "impostos, lojas, editora e financiador. Desenvolvimento: € 113.826 "
                "até lançamento e € 12.109 em patches; equipe de 3 e cerca de 12 meses."
            )
        elif row["id"] == "mixolumia-real-steam-bruta":
            row["comparavel_com_modelo"] = False
            row["observacao"] = (
                "O desenvolvedor reportou 713 unidades e US$ 6.202 brutos na Steam "
                "até junho de 2021 (pouco mais de 10 meses após o lançamento Steam). "
                "Valor parcial, não receita vitalícia."
            )

    json_path.write_text(
        json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    csv_path = DATA / "referencias_mercado.csv"
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, delimiter=";"))
    for row in base["dados"]:
        current = next((item for item in rows if item["id"] == row["id"]), None)
        if current is None:
            continue
        for key, value in row.items():
            current[key] = "" if value is None else str(value)
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
            delimiter=";",
            quoting=csv.QUOTE_ALL,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    # Mantém os arquivos usados como fallback estático do frontend iguais à base.
    for name in ("referencias_mercado.json", "referencias_mercado.csv"):
        shutil.copy2(DATA / name, FRONTEND_PUBLIC / name)

    with sqlite3.connect(DB) as connection:
        before = connection.execute("SELECT count(*) FROM analises").fetchone()[0]
        for row in base["dados"]:
            connection.execute(
                "UPDATE referencias_mercado SET dados = ? WHERE id = ?",
                (json.dumps(row, ensure_ascii=False), row["id"]),
            )
        after = connection.execute("SELECT count(*) FROM analises").fetchone()[0]
        references = connection.execute(
            "SELECT count(*) FROM referencias_mercado"
        ).fetchone()[0]
        connection.commit()
    if before != after:
        raise RuntimeError("O histórico de análises mudou durante a sincronização.")
    print(f"Referências sincronizadas: {references}; análises preservadas: {after}.")


if __name__ == "__main__":
    main()
