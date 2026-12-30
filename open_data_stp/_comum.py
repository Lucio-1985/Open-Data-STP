"""Funções partilhadas pelos módulos de APIs internacionais (OMS, UNESCO, ONU).

Formato longo comum a todos:

    indicador_codigo, indicador_nome, tema, unidade, desagregacao, ano, valor,
    limite_inferior, limite_superior, fonte_original, data_extracao
"""
from __future__ import annotations

import json
import time
import warnings
from datetime import date
from pathlib import Path

import pandas as pd
import requests

CABECALHOS = {"User-Agent": "Open-Data-STP (https://github.com/Lucio-1985/Open-Data-STP)"}
COLUNAS = ["indicador_codigo", "indicador_nome", "tema", "unidade", "desagregacao", "ano", "valor",
           "limite_inferior", "limite_superior", "fonte_original"]
# desagregações que representam o total (usadas no resumo)
TOTAIS = ("", "Total", "Ambos os sexos")


class ErroAPI(RuntimeError):
    pass


def pedido(url: str, params: dict | None = None, sessao=None, tentativas: int = 3):
    """GET com algumas tentativas; devolve o JSON."""
    s = sessao or requests
    ultimo = None
    for i in range(tentativas):
        try:
            r = s.get(url, params=params, headers=CABECALHOS, timeout=90)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            ultimo = e
            time.sleep(2 * (i + 1))
    raise ErroAPI(f"Não foi possível obter {url}: {ultimo}")


def tabela_vazia() -> pd.DataFrame:
    return pd.DataFrame(columns=COLUNAS)


def obter_varios(indicadores: dict, obter_json, para_tabela, verbose: bool = True):
    """Percorre os indicadores; devolve (tabela longa, respostas originais, falhas)."""
    partes, brutos, falhas = [], {}, {}
    n = len(indicadores)
    for i, c in enumerate(indicadores, 1):
        try:
            b = obter_json(c)
            brutos[c] = b
            df = para_tabela(c, b)
            if df.empty:
                falhas[c] = "sem valores para STP"
            else:
                partes.append(df)
            if verbose:
                anos = df.ano.nunique() if len(df) else 0
                print(f"[{i:2d}/{n}] {c:26s} {anos:3d} anos  {len(df):4d} valores")
        except ErroAPI as e:
            falhas[c] = str(e)
            if verbose:
                print(f"[{i:2d}/{n}] {c:26s} ERRO: {e}")
    with warnings.catch_warnings():
        # colunas sem valores (ex.: limites de incerteza) em algumas fontes: aviso inofensivo do pandas
        warnings.simplefilter("ignore", FutureWarning)
        longo = pd.concat(partes, ignore_index=True) if partes else tabela_vazia()
    if len(longo):
        longo = longo.sort_values(["tema", "indicador_codigo", "desagregacao", "ano"]).reset_index(drop=True)
    return longo, brutos, falhas


def resumo(longo: pd.DataFrame, indicadores: dict, falhas: dict) -> pd.DataFrame:
    """Uma linha por indicador: período e último valor (do total, quando há desagregações)."""
    linhas = []
    for c, (nome, tema, unidade) in indicadores.items():
        d = longo[longo.indicador_codigo == c]
        base = {"indicador_codigo": c, "indicador_nome": nome, "tema": tema, "unidade": unidade}
        if len(d):
            tot = d[d.desagregacao.isin(TOTAIS)]
            if tot.empty:
                tot = d[d.desagregacao == d.desagregacao.value_counts().index[0]]
            u = tot.sort_values("ano").iloc[-1]
            base.update(primeiro_ano=int(d.ano.min()), ultimo_ano=int(d.ano.max()), anos_com_dados=int(d.ano.nunique()),
                        desagregacoes=int(d.desagregacao.nunique()), ultimo_valor=u.valor,
                        ultimo_valor_refere=u.desagregacao or "total", observacao="")
        else:
            base.update(primeiro_ano=None, ultimo_ano=None, anos_com_dados=0, desagregacoes=0,
                        ultimo_valor=None, ultimo_valor_refere="", observacao=falhas.get(c, "sem dados"))
        linhas.append(base)
    r = pd.DataFrame(linhas)
    for c in ("primeiro_ano", "ultimo_ano"):
        r[c] = r[c].astype("Int64")
    return r


def gravar_excel(longo, res, ficheiro: Path, leia_me: list):
    from openpyxl.styles import Alignment, Font, PatternFill

    largo = longo.pivot_table(index=["tema", "indicador_nome", "unidade", "desagregacao", "indicador_codigo"],
                              columns="ano", values="valor", aggfunc="first").reset_index()
    largo.columns = [str(c) for c in largo.columns]
    ficheiro.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ficheiro, engine="openpyxl") as xw:
        pd.DataFrame(leia_me, columns=["Campo", "Descrição"]).to_excel(xw, sheet_name="Leia-me", index=False)
        res.to_excel(xw, sheet_name="Indicadores", index=False)
        largo.to_excel(xw, sheet_name="Tabela", index=False)
        longo.to_excel(xw, sheet_name="Dados", index=False)
        for ws in xw.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="1F4E78")
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "F2" if ws.title == "Tabela" else "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 12
        for wsn, larg in (("Leia-me", {"A": 20, "B": 110}), ("Indicadores", {"B": 50, "C": 28, "D": 24, "J": 22, "K": 40}),
                          ("Tabela", {"A": 26, "B": 50, "C": 22, "D": 26, "E": 24}),
                          ("Dados", {"A": 24, "B": 50, "C": 28, "D": 22, "E": 26, "J": 40})):
            for k, v in larg.items():
                xw.book[wsn].column_dimensions[k].width = v


def gravar(nome: str, longo, res, brutos, leia_me, raiz: Path = Path(".")):
    """Grava brutos (JSON), limpos (CSV, fim de linha LF) e Excel."""
    hoje = date.today().isoformat()
    longo = longo.copy()
    longo["data_extracao"] = hoje
    pb = raiz / "dados" / "brutos" / nome
    pl = raiz / "dados" / "limpos" / nome
    pb.mkdir(parents=True, exist_ok=True)
    pl.mkdir(parents=True, exist_ok=True)
    with open(pb / f"{nome}_stp_{hoje}.json", "w", encoding="utf-8") as f:
        json.dump(brutos, f, ensure_ascii=False)
    longo.to_csv(pl / f"{nome}_stp.csv", index=False, encoding="utf-8", lineterminator="\n")
    res.to_csv(pl / "indicadores.csv", index=False, encoding="utf-8", lineterminator="\n")
    leia = [("Data de extração", hoje)] + list(leia_me)
    gravar_excel(longo, res, raiz / "dados" / "excel" / f"{nome}.xlsx", leia)
    return longo


def mensagem_final(nome: str, longo, falhas):
    print(f"\n{longo.indicador_codigo.nunique() if len(longo) else 0} indicadores com dados, {len(longo)} valores.")
    if falhas:
        print("Sem dados:", ", ".join(falhas))
    print("Ficheiros gravados:")
    print(f"  brutos: dados/brutos/{nome}/ (JSON com a data de hoje)")
    print(f"  limpos: dados/limpos/{nome}/{nome}_stp.csv e indicadores.csv")
    print(f"  Excel:  dados/excel/{nome}.xlsx")
