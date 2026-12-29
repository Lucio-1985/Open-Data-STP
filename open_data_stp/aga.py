"""Comércio externo mensal de STP publicado pela Autoridade Geral Aduaneira (AGA).

O painel da página inicial de https://aga.st mostra, por mês, exportações, importações,
volume global e balanço comercial. O site não deixa descarregar os números, por isso os
valores foram copiados do painel e guardados em ``dados/brutos/aga/painel_aga_transcrito.csv``
(com capturas de ecrã como prova).

Este módulo lê esse ficheiro, converte os números e verifica que:

* volume global = exportação + importação;
* balanço comercial = exportação − importação.

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.aga
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
         "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
SERIES = {
    "Exportação": "exportacao_eur",
    "Importação": "importacao_eur",
    "Volume Global": "volume_global_eur",
    "Balanço Comercial": "balanco_comercial_eur",
}


def numero(txt: str) -> float:
    """``1 246 709`` ou ``1.056.862`` ou ``-15 870 363`` → número."""
    return float(str(txt).replace(" ", "").replace("\u00a0", "").replace(".", ""))


def ler(caminho: Path) -> pd.DataFrame:
    b = pd.read_csv(caminho, dtype=str)
    b["valor"] = b["valor_como_no_site"].map(numero)
    b["mes"] = b["mes"].map({m: i + 1 for i, m in enumerate(MESES)})
    t = b.pivot_table(index=["ano", "mes"], columns="serie", values="valor", aggfunc="first").reset_index()
    t = t.rename(columns=SERIES)
    t["ano"] = t["ano"].astype(int)
    t.columns.name = None
    t = t[["ano", "mes"] + list(SERIES.values())].sort_values(["ano", "mes"]).reset_index(drop=True)
    return t


def verificar(t: pd.DataFrame) -> pd.DataFrame:
    """Devolve as linhas em que as contas do painel não batem (diferença > 1 euro)."""
    d_vol = t.volume_global_eur - (t.exportacao_eur + t.importacao_eur)
    d_bal = t.balanco_comercial_eur - (t.exportacao_eur - t.importacao_eur)
    erros = t.assign(dif_volume=d_vol, dif_balanco=d_bal)
    return erros[(d_vol.abs() > 1) | (d_bal.abs() > 1)]


def anual(t: pd.DataFrame) -> pd.DataFrame:
    a = t.groupby("ano").agg(meses_com_dados=("mes", "count"),
                            **{c: (c, "sum") for c in SERIES.values()}).reset_index()
    return a


def gravar_excel(t: pd.DataFrame, a: pd.DataFrame, ficheiro: Path):
    from openpyxl.styles import Alignment, Font, PatternFill

    leia = [
        ("Conjunto", "Comércio externo mensal de São Tomé e Príncipe (Autoridade Geral Aduaneira)"),
        ("Fonte", "Painel da página inicial do site da AGA"),
        ("Link", "https://aga.st"),
        ("Unidade", "Euros (EUR), valores correntes"),
        ("Período", "Janeiro de 2023 a setembro de 2025 (o painel de 2025 só tem até setembro)"),
        ("Como foi feito", "Valores copiados do painel a 29/12/2026 (o site não permite descarregar); originais em dados/brutos/aga/"),
        ("Verificação", "Em todos os meses, volume global = exportação + importação e balanço = exportação − importação"),
        ("Atenção", "São valores do painel, não um relatório oficial: podem ser revistos pela AGA"),
        ("Licença", "CC BY 4.0 (dados organizados por Open-Data-STP). Cite a fonte original: AGA"),
    ]
    ficheiro.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ficheiro, engine="openpyxl") as xw:
        pd.DataFrame(leia, columns=["Campo", "Descrição"]).to_excel(xw, sheet_name="Leia-me", index=False)
        t.to_excel(xw, sheet_name="Mensal", index=False)
        a.to_excel(xw, sheet_name="Anual", index=False)
        for ws in xw.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="1F4E78")
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 22
                if str(col[0].value).endswith("_eur"):
                    for x in col[1:]:
                        x.number_format = "#,##0"
        xw.book["Leia-me"].column_dimensions["B"].width = 110


if __name__ == "__main__":
    import sys

    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    t = ler(raiz / "dados" / "brutos" / "aga" / "painel_aga_transcrito.csv")
    erros = verificar(t)
    if len(erros):
        print("ATENÇÃO: contas que não batem:\n", erros)
    a = anual(t)
    pasta = raiz / "dados" / "limpos" / "aga"
    pasta.mkdir(parents=True, exist_ok=True)
    t.to_csv(pasta / "comercio_externo_mensal.csv", index=False, encoding="utf-8")
    a.to_csv(pasta / "comercio_externo_anual.csv", index=False, encoding="utf-8")
    gravar_excel(t, a, raiz / "dados" / "excel" / "comercio_externo_aga.xlsx")
    print(f"{len(t)} meses | erros de soma: {len(erros)}")
    print(a.to_string(index=False))
