"""Indicadores de São Tomé e Príncipe na API DataMapper do FMI.

Inclui o World Economic Outlook (WEO), com **projeções**, e as Perspetivas Económicas Regionais
para África (com o saldo orçamental com e sem donativos). API pública, sem chave:

    https://www.imf.org/external/datamapper/api/v2/<indicador>/STP

Uso na linha de comandos (a partir da pasta do projeto)::

    python -m open_data_stp.fmi

Grava:

* ``dados/brutos/fmi/fmi_stp_<data>.json``  – resposta original da API (só a parte de STP);
* ``dados/limpos/fmi/fmi_stp.csv``          – formato longo, com a coluna ``tipo`` (observado / projeção);
* ``dados/limpos/fmi/indicadores.csv``      – lista dos indicadores, edição da fonte e últimos valores;
* ``dados/excel/fmi.xlsx``                  – as mesmas tabelas em Excel.
"""
from __future__ import annotations

import json
import re
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

API = "https://www.imf.org/external/datamapper/api/v2/{codigo}/{pais}"
PAIS = "STP"
CABECALHOS = {"User-Agent": "Open-Data-STP (https://github.com/Lucio-1985/Open-Data-STP)"}

# código -> (nome em português, tema do inventário, unidade)
INDICADORES = {
    # World Economic Outlook
    "NGDP_RPCH": ("Crescimento real do PIB", "Economia e contas nacionais", "%"),
    "NGDPD": ("PIB a preços correntes", "Economia e contas nacionais", "mil milhões de USD"),
    "NGDPDPC": ("PIB por habitante", "Economia e contas nacionais", "USD"),
    "PPPPC": ("PIB por habitante em paridade de poder de compra", "Economia e contas nacionais", "USD PPC"),
    "PCPIPCH": ("Inflação média (preços no consumidor)", "Preços", "%"),
    "PCPIEPCH": ("Inflação em fim de período (dezembro)", "Preços", "%"),
    "BCA": ("Saldo da balança corrente", "Comércio externo", "mil milhões de USD"),
    "BCA_NGDPD": ("Saldo da balança corrente", "Comércio externo", "% do PIB"),
    "GGXCNL_NGDP": ("Saldo orçamental das administrações públicas", "Finanças públicas", "% do PIB"),
    "GGXWDG_NGDP": ("Dívida pública bruta", "Finanças públicas", "% do PIB"),
    "LP": ("População", "População e demografia", "milhões de pessoas"),
    "LUR": ("Taxa de desemprego", "Emprego", "%"),
    # Perspetivas Económicas Regionais — África Subsariana
    "GGXCNL_GDP": ("Saldo orçamental global, incluindo donativos", "Finanças públicas", "% do PIB"),
    "GGXCNLXG_GDP": ("Saldo orçamental global, excluindo donativos", "Finanças públicas", "% do PIB"),
    "GGRXG_GDP": ("Receita pública, excluindo donativos", "Finanças públicas", "% do PIB"),
    "GGX_GDP": ("Despesa pública", "Finanças públicas", "% do PIB"),
    "GGXWDG_GDP": ("Dívida pública", "Finanças públicas", "% do PIB"),
    "BCA_GDP": ("Balança corrente externa, incluindo donativos", "Comércio externo", "% do PIB"),
}


class ErroAPI(RuntimeError):
    pass


def _pedido(url: str, sessao=None, tentativas: int = 3):
    s = sessao or requests
    ultimo = None
    for i in range(tentativas):
        try:
            r = s.get(url, headers=CABECALHOS, timeout=60)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            ultimo = e
            time.sleep(2 * (i + 1))
    raise ErroAPI(f"Não foi possível obter {url}: {ultimo}")


def _ano_projecao(meta: dict):
    """Procura nos metadados o primeiro ano de projeção (a chave exata pode mudar entre versões)."""
    for k, v in (meta or {}).items():
        if "proj" in str(k).lower():
            m = re.search(r"(19|20)\d\d", str(v))
            if m:
                return int(m.group())
    return None


def obter_json(codigo: str, pais: str = PAIS, sessao=None) -> dict:
    """Devolve {'meta': {...}, 'valores': {ano: valor}} para um indicador e país."""
    resp = _pedido(API.format(codigo=codigo, pais=pais), sessao)
    if not isinstance(resp, dict):
        raise ErroAPI(f"{codigo}: resposta inesperada")
    valores = (resp.get("values") or {}).get(codigo, {}).get(pais, {}) or {}
    meta = (resp.get("indicators") or {}).get(codigo, {}) or {}
    return {"meta": meta, "valores": valores}


def para_tabela(codigo: str, bruto: dict) -> pd.DataFrame:
    nome, tema, unidade = INDICADORES.get(codigo, ("", "", ""))
    meta = bruto.get("meta", {})
    ano_proj = _ano_projecao(meta)
    if ano_proj is None:
        # Sem a informação nos metadados: nas edições do FMI, as projeções começam no ano corrente
        ano_proj = date.today().year
    fonte = meta.get("source") or meta.get("dataset") or ""
    linhas = []
    for ano, valor in (bruto.get("valores") or {}).items():
        if valor is None or not re.fullmatch(r"\d{4}", str(ano)):
            continue
        ano = int(ano)
        linhas.append({
            "indicador_codigo": codigo,
            "indicador_nome": nome or meta.get("label", ""),
            "tema": tema,
            "unidade": unidade or meta.get("unit", ""),
            "ano": ano,
            "valor": float(valor),
            "tipo": "projeção" if (ano_proj is not None and ano >= ano_proj) else "observado/estimado",
            "fonte_fmi": fonte,
        })
    cols = ["indicador_codigo", "indicador_nome", "tema", "unidade", "ano", "valor", "tipo", "fonte_fmi"]
    return pd.DataFrame(linhas, columns=cols).sort_values("ano").reset_index(drop=True)


def obter(codigo: str, pais: str = PAIS, sessao=None) -> pd.DataFrame:
    return para_tabela(codigo, obter_json(codigo, pais, sessao))


def obter_varios(codigos=None, pais: str = PAIS, sessao=None, verbose: bool = True):
    codigos = list(codigos or INDICADORES)
    partes, brutos, falhas = [], {}, {}
    for i, c in enumerate(codigos, 1):
        try:
            b = obter_json(c, pais, sessao)
            brutos[c] = b
            df = para_tabela(c, b)
            if df.empty:
                falhas[c] = "sem valores para STP"
            partes.append(df)
            if verbose:
                n_proj = int((df.tipo == "projeção").sum())
                extra = f" (dos quais {n_proj} de projeção)" if n_proj else ""
                print(f"[{i:2d}/{len(codigos)}] {c:14s} {len(df):3d} anos{extra}")
        except ErroAPI as e:
            falhas[c] = str(e)
            if verbose:
                print(f"[{i:2d}/{len(codigos)}] {c:14s} ERRO: {e}")
    partes = [p for p in partes if not p.empty]
    longo = pd.concat(partes, ignore_index=True) if partes else para_tabela("", {})
    return longo, brutos, falhas


def resumo_indicadores(longo: pd.DataFrame, brutos: dict, falhas: dict) -> pd.DataFrame:
    linhas = []
    for c, (nome, tema, unidade) in INDICADORES.items():
        d = longo[longo.indicador_codigo == c]
        obs = d[d.tipo != "projeção"]
        meta = brutos.get(c, {}).get("meta", {})
        base = {"indicador_codigo": c, "indicador_nome": nome, "tema": tema, "unidade": unidade,
                "fonte_fmi": meta.get("source", ""), "primeiro_ano_projecao": _ano_projecao(meta)}
        if len(d):
            base.update(primeiro_ano=int(d.ano.min()), ultimo_ano=int(d.ano.max()),
                        ultimo_ano_observado=int(obs.ano.max()) if len(obs) else None,
                        ultimo_valor_observado=obs.iloc[-1].valor if len(obs) else None,
                        observacao="")
        else:
            base.update(primeiro_ano=None, ultimo_ano=None, ultimo_ano_observado=None,
                        ultimo_valor_observado=None, observacao=falhas.get(c, "sem dados"))
        linhas.append(base)
    r = pd.DataFrame(linhas)
    for c in ("primeiro_ano", "ultimo_ano", "ultimo_ano_observado", "primeiro_ano_projecao"):
        r[c] = r[c].astype("Int64")
    return r


def gravar_excel(longo, resumo, ficheiro: Path, data_extracao: str):
    from openpyxl.styles import Alignment, Font, PatternFill

    largo = longo.pivot_table(index=["tema", "indicador_nome", "unidade", "indicador_codigo"],
                              columns="ano", values="valor", aggfunc="first").reset_index()
    largo.columns = [str(c) for c in largo.columns]
    leia = [
        ("Conjunto", "Indicadores de São Tomé e Príncipe — FMI (World Economic Outlook e Perspetivas Económicas Regionais para África)"),
        ("Fonte", "Fundo Monetário Internacional, API DataMapper"),
        ("Link", "https://www.imf.org/external/datamapper/profile/STP"),
        ("Data de extração", data_extracao),
        ("Projeções", "A coluna 'tipo' indica os anos de projeção do FMI. Na folha 'Tabela', os anos de projeção estão a cinzento."),
        ("Como foi feito", "python -m open_data_stp.fmi (descarrega e organiza automaticamente)"),
        ("Atenção", "O FMI revê os números em cada edição (abril e outubro). Guarde a data de extração quando citar."),
        ("Licença", "Termos de uso do FMI: uso livre com citação da fonte (IMF, World Economic Outlook / DataMapper)"),
    ]
    ficheiro.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ficheiro, engine="openpyxl") as xw:
        pd.DataFrame(leia, columns=["Campo", "Descrição"]).to_excel(xw, sheet_name="Leia-me", index=False)
        resumo.to_excel(xw, sheet_name="Indicadores", index=False)
        largo.to_excel(xw, sheet_name="Tabela", index=False)
        longo.to_excel(xw, sheet_name="Dados", index=False)
        cab = PatternFill("solid", fgColor="1F4E78")
        for ws in xw.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = cab
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "E2" if ws.title == "Tabela" else "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 12
        # anos de projeção a cinzento na folha Tabela
        ws = xw.book["Tabela"]
        anos_proj = set(longo.loc[longo.tipo == "projeção", "ano"].astype(str))
        cinza = PatternFill("solid", fgColor="D9D9D9")
        for c in ws[1]:
            if str(c.value) in anos_proj:
                for cel in ws.iter_cols(min_col=c.column, max_col=c.column, min_row=2):
                    for x in cel:
                        x.fill = cinza
        for wsn, larg in (("Leia-me", {"A": 20, "B": 110}), ("Indicadores", {"B": 50, "C": 28, "D": 20, "E": 40}),
                          ("Tabela", {"A": 26, "B": 50, "C": 20, "D": 16}), ("Dados", {"B": 50, "C": 28, "D": 20, "H": 40})):
            for k, v in larg.items():
                xw.book[wsn].column_dimensions[k].width = v


def atualizar(raiz: Path = Path("."), sessao=None):
    hoje = date.today().isoformat()
    longo, brutos, falhas = obter_varios(sessao=sessao)
    if longo.empty:
        raise ErroAPI("Nenhum indicador foi descarregado. Verifique a ligação à internet.")
    longo["data_extracao"] = hoje
    pb = raiz / "dados" / "brutos" / "fmi"
    pl = raiz / "dados" / "limpos" / "fmi"
    pb.mkdir(parents=True, exist_ok=True)
    pl.mkdir(parents=True, exist_ok=True)
    with open(pb / f"fmi_stp_{hoje}.json", "w", encoding="utf-8") as f:
        json.dump(brutos, f, ensure_ascii=False)
    resumo = resumo_indicadores(longo, brutos, falhas)
    longo.to_csv(pl / "fmi_stp.csv", index=False, encoding="utf-8", lineterminator="\n")
    resumo.to_csv(pl / "indicadores.csv", index=False, encoding="utf-8", lineterminator="\n")
    gravar_excel(longo, resumo, raiz / "dados" / "excel" / "fmi.xlsx", hoje)
    return longo, resumo, falhas


if __name__ == "__main__":
    import sys

    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    longo, resumo, falhas = atualizar(raiz)
    print(f"\n{longo.indicador_codigo.nunique()} indicadores com dados, {len(longo)} valores "
          f"({int((longo.tipo == 'projeção').sum())} de projeção).")
    if falhas:
        print("Sem dados:", ", ".join(falhas))
    print("Ficheiros gravados:")
    print("  brutos: dados/brutos/fmi/ (JSON com a data de hoje)")
    print("  limpos: dados/limpos/fmi/fmi_stp.csv e indicadores.csv")
    print("  Excel:  dados/excel/fmi.xlsx")
