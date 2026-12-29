"""Atualiza ``inventario/inventario_fontes.xlsx`` a partir de ``inventario_fontes.csv``.

O CSV é a versão principal do inventário. Este script reescreve a folha "Inventario"
do Excel com as linhas do CSV, mantendo a formatação, os menus de escolha (folha "Listas")
e as cores da coluna ``acesso``. Também verifica que os valores das colunas com lista fixa
estão em ``listas.csv`` e que não há ids repetidos.

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.inventario
"""
from __future__ import annotations

import csv
import sys
from copy import copy
from pathlib import Path

import openpyxl


def validar(linhas, listas):
    erros = []
    ids = [l["id"] for l in linhas]
    erros += [f"id repetido: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for l in linhas:
        for col, vals in listas.items():
            if l.get(col) and l[col] not in vals:
                erros.append(f"{l['id']}: '{l[col]}' não está na lista '{col}'")
        if not l.get("link"):
            erros.append(f"{l['id']}: sem link")
    return erros


def atualizar(pasta: Path):
    linhas = list(csv.DictReader(open(pasta / "inventario_fontes.csv", encoding="utf-8")))
    listas = {}
    for r in csv.DictReader(open(pasta / "listas.csv", encoding="utf-8")):
        listas.setdefault(r["lista"], set()).add(r["valor"])
    erros = validar(linhas, listas)
    if erros:
        raise SystemExit("Erros no inventário:\n" + "\n".join(erros))

    xl = pasta / "inventario_fontes.xlsx"
    wb = openpyxl.load_workbook(xl)
    ws = wb["Inventario"]
    cab = [c.value for c in ws[1]]
    modelo = [copy(c._style) for c in ws[2]]
    ws.delete_rows(2, ws.max_row)
    for i, l in enumerate(linhas, start=2):
        for j, col in enumerate(cab, start=1):
            c = ws.cell(row=i, column=j, value=l.get(col, ""))
            c._style = copy(modelo[j - 1])
    ws.auto_filter.ref = f"A1:{openpyxl.utils.get_column_letter(len(cab))}{len(linhas) + 1}"

    # folha "Listas": reescrever os valores e ajustar o tamanho dos menus de escolha
    wl = wb["Listas"]
    ordem = [c.value for c in wl[1]]
    por_lista = {}
    for r in csv.DictReader(open(pasta / "listas.csv", encoding="utf-8")):
        por_lista.setdefault(r["lista"], []).append(r["valor"])
    modelo_l = copy(wl.cell(row=2, column=1)._style)
    wl.delete_rows(2, wl.max_row)
    for j, nome in enumerate(ordem, start=1):
        for i, v in enumerate(por_lista.get(nome, []), start=2):
            c = wl.cell(row=i, column=j, value=v)
            c._style = copy(modelo_l)
    for dv in ws.data_validations.dataValidation:
        f = dv.formula1 or ""
        if f.startswith("Listas!"):
            letra = f.split("$")[1]
            nome = ordem[openpyxl.utils.column_index_from_string(letra) - 1]
            dv.formula1 = f"Listas!${letra}$2:${letra}${len(por_lista[nome]) + 1}"
    wb.save(xl)
    return len(linhas)


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    n = atualizar(raiz / "inventario")
    print(f"Inventário atualizado: {n} linhas, sem erros.")
