"""Indicadores de São Tomé e Príncipe nos World Development Indicators (WDI) do Banco Mundial.

Usa a API pública do Banco Mundial (sem chave, sem registo):
https://api.worldbank.org/v2/country/STP/indicator/<código>?source=2&format=json

Uso na linha de comandos (a partir da pasta do projeto)::

    python -m open_data_stp.banco_mundial

Isto descarrega os indicadores da lista ``INDICADORES`` e grava:

* ``dados/brutos/banco_mundial/wdi_stp_<data>.json``  – resposta original da API;
* ``dados/limpos/banco_mundial/wdi_stp.csv``          – formato longo (uma linha por indicador e ano);
* ``dados/limpos/banco_mundial/indicadores.csv``      – lista dos indicadores, com o último valor;
* ``dados/excel/banco_mundial_wdi.xlsx``              – as mesmas tabelas em Excel.

Uso em Python::

    from open_data_stp import banco_mundial as bm
    df = bm.obter("SP.POP.TOTL")              # um indicador
    df = bm.obter_varios(["SP.POP.TOTL", "NY.GDP.MKTP.CD"])
"""
from __future__ import annotations

import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

API = "https://api.worldbank.org/v2/country/{pais}/indicator/{codigo}"
PAIS = "STP"
FONTE_WDI = 2  # World Development Indicators

# código -> (nome em português, tema do inventário, unidade)
INDICADORES = {
    # Economia
    "NY.GDP.MKTP.CD": ("PIB (dólares correntes)", "Economia e contas nacionais", "USD"),
    "NY.GDP.PCAP.CD": ("PIB por habitante (dólares correntes)", "Economia e contas nacionais", "USD"),
    "NY.GDP.MKTP.KD.ZG": ("Crescimento real do PIB", "Economia e contas nacionais", "%"),
    "FP.CPI.TOTL.ZG": ("Inflação (preços no consumidor)", "Preços", "%"),
    "PA.NUS.FCRF": ("Taxa de câmbio oficial (dobras por dólar, média)", "Moeda e banca", "STN por USD"),
    "NE.EXP.GNFS.ZS": ("Exportações de bens e serviços", "Comércio externo", "% do PIB"),
    "NE.IMP.GNFS.ZS": ("Importações de bens e serviços", "Comércio externo", "% do PIB"),
    "BX.TRF.PWKR.CD.DT": ("Remessas de emigrantes recebidas", "Economia e contas nacionais", "USD"),
    "DT.ODA.ODAT.CD": ("Ajuda pública ao desenvolvimento recebida", "Finanças públicas", "USD"),
    "ST.INT.ARVL": ("Chegadas de turistas internacionais", "Turismo", "número"),
    # População
    "SP.POP.TOTL": ("População total", "População e demografia", "pessoas"),
    "SP.POP.GROW": ("Crescimento da população", "População e demografia", "%"),
    "SP.URB.TOTL.IN.ZS": ("População urbana", "População e demografia", "% da população"),
    "SP.DYN.LE00.IN": ("Esperança de vida à nascença", "População e demografia", "anos"),
    "SP.DYN.TFRT.IN": ("Índice sintético de fecundidade", "População e demografia", "filhos por mulher"),
    # Educação
    "SE.PRM.ENRR": ("Taxa bruta de escolarização no ensino primário", "Educação", "%"),
    "SE.SEC.ENRR": ("Taxa bruta de escolarização no ensino secundário", "Educação", "%"),
    "SE.TER.ENRR": ("Taxa bruta de escolarização no ensino superior", "Educação", "%"),
    "SE.PRM.CMPT.ZS": ("Taxa de conclusão do ensino primário", "Educação", "%"),
    "SE.ADT.LITR.ZS": ("Taxa de alfabetização de adultos (15+ anos)", "Educação", "%"),
    "SE.PRM.ENRL.TC.ZS": ("Alunos por professor no ensino primário", "Educação", "alunos"),
    "SE.XPD.TOTL.GD.ZS": ("Despesa pública em educação", "Educação", "% do PIB"),
    # Saúde
    "SP.DYN.IMRT.IN": ("Mortalidade infantil", "Saúde", "por 1 000 nados-vivos"),
    "SH.DYN.MORT": ("Mortalidade de menores de 5 anos", "Saúde", "por 1 000 nados-vivos"),
    "SH.STA.MMRT": ("Mortalidade materna (estimativa modelada)", "Saúde", "por 100 000 nados-vivos"),
    "SH.IMM.MEAS": ("Vacinação contra o sarampo (12–23 meses)", "Saúde", "%"),
    "SH.MLR.INCD.P3": ("Incidência do paludismo", "Saúde", "por 1 000 pessoas em risco"),
    "SH.STA.STNT.ZS": ("Atraso de crescimento em menores de 5 anos", "Saúde", "%"),
    "SH.XPD.CHEX.GD.ZS": ("Despesa corrente em saúde", "Saúde", "% do PIB"),
    "SH.MED.PHYS.ZS": ("Médicos", "Saúde", "por 1 000 habitantes"),
    "SH.H2O.BASW.ZS": ("Acesso a água potável (serviço básico)", "Condições de vida e pobreza", "% da população"),
    "SH.STA.BASS.ZS": ("Acesso a saneamento (serviço básico)", "Condições de vida e pobreza", "% da população"),
    # Emprego e pobreza
    "SL.UEM.TOTL.ZS": ("Taxa de desemprego (estimativa modelada da OIT)", "Emprego", "% da população ativa"),
    "SI.POV.GINI": ("Índice de Gini", "Condições de vida e pobreza", "índice 0–100"),
    # Energia, comunicações e ambiente
    "EG.ELC.ACCS.ZS": ("Acesso à eletricidade", "Energia", "% da população"),
    "EG.FEC.RNEW.ZS": ("Energia renovável no consumo final", "Energia", "%"),
    "IT.NET.USER.ZS": ("Utilizadores de internet", "Transportes e comunicações", "% da população"),
    "IT.CEL.SETS.P2": ("Assinaturas de telemóvel", "Transportes e comunicações", "por 100 habitantes"),
    "AG.LND.FRST.ZS": ("Área florestal", "Ambiente e clima", "% do território"),
}


class ErroAPI(RuntimeError):
    pass


def _pedido(url: str, params: dict, sessao=None, tentativas: int = 3):
    """Faz o pedido à API com algumas tentativas (a ligação pode falhar)."""
    s = sessao or requests
    ultimo = None
    for i in range(tentativas):
        try:
            r = s.get(url, params=params, timeout=60)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            ultimo = e
            time.sleep(2 * (i + 1))
    raise ErroAPI(f"Não foi possível obter {url}: {ultimo}")


def obter_json(codigo: str, pais: str = PAIS, sessao=None) -> list:
    """Devolve a lista de observações da API (todas as páginas) para um indicador."""
    url = API.format(pais=pais, codigo=codigo)
    params = {"format": "json", "source": FONTE_WDI, "per_page": 1000, "page": 1}
    obs = []
    while True:
        resp = _pedido(url, params, sessao)
        # Em caso de erro, a API devolve [{"message": [...]}]
        if not isinstance(resp, list) or len(resp) < 2:
            msg = resp[0].get("message") if isinstance(resp, list) and resp and isinstance(resp[0], dict) else resp
            raise ErroAPI(f"{codigo}: {msg}")
        meta, dados = resp[0], resp[1] or []
        obs.extend(dados)
        if params["page"] >= int(meta.get("pages", 1) or 1):
            break
        params["page"] += 1
    return obs


def para_tabela(codigo: str, obs: list) -> pd.DataFrame:
    nome, tema, unidade = INDICADORES.get(codigo, ("", "", ""))
    linhas = []
    for o in obs:
        if o.get("value") is None:
            continue
        linhas.append({
            "indicador_codigo": codigo,
            "indicador_nome": nome or o.get("indicator", {}).get("value", ""),
            "tema": tema,
            "unidade": unidade,
            "ano": int(o["date"]),
            "valor": float(o["value"]),
            "nome_original_bm": o.get("indicator", {}).get("value", ""),
        })
    df = pd.DataFrame(linhas, columns=["indicador_codigo", "indicador_nome", "tema", "unidade",
                                       "ano", "valor", "nome_original_bm"])
    return df.sort_values("ano").reset_index(drop=True)


def obter(codigo: str, pais: str = PAIS, sessao=None) -> pd.DataFrame:
    """Um indicador em formato longo (ano, valor)."""
    return para_tabela(codigo, obter_json(codigo, pais, sessao))


def obter_varios(codigos=None, pais: str = PAIS, sessao=None, verbose: bool = True):
    """Vários indicadores. Devolve (tabela longa, respostas originais, indicadores sem dados)."""
    codigos = list(codigos or INDICADORES)
    partes, brutos, falhas = [], {}, {}
    for i, c in enumerate(codigos, 1):
        try:
            obs = obter_json(c, pais, sessao)
            brutos[c] = obs
            df = para_tabela(c, obs)
            if df.empty:
                falhas[c] = "sem valores para STP"
            partes.append(df)
            if verbose:
                print(f"[{i:2d}/{len(codigos)}] {c:22s} {len(df):3d} anos")
        except ErroAPI as e:
            falhas[c] = str(e)
            if verbose:
                print(f"[{i:2d}/{len(codigos)}] {c:22s} ERRO: {e}")
    longo = pd.concat(partes, ignore_index=True) if partes else para_tabela("", [])
    return longo, brutos, falhas


def resumo_indicadores(longo: pd.DataFrame, falhas: dict) -> pd.DataFrame:
    """Uma linha por indicador: período coberto e último valor."""
    linhas = []
    for c, (nome, tema, unidade) in INDICADORES.items():
        d = longo[longo.indicador_codigo == c]
        if len(d):
            u = d.iloc[-1]
            linhas.append({"indicador_codigo": c, "indicador_nome": nome, "tema": tema, "unidade": unidade,
                           "primeiro_ano": int(d.ano.min()), "ultimo_ano": int(u.ano), "ultimo_valor": u.valor,
                           "anos_com_dados": len(d), "observacao": ""})
        else:
            linhas.append({"indicador_codigo": c, "indicador_nome": nome, "tema": tema, "unidade": unidade,
                           "primeiro_ano": None, "ultimo_ano": None, "ultimo_valor": None,
                           "anos_com_dados": 0, "observacao": falhas.get(c, "sem dados")})
    r = pd.DataFrame(linhas)
    for c in ("primeiro_ano", "ultimo_ano"):
        r[c] = r[c].astype("Int64")
    return r


def gravar_excel(longo: pd.DataFrame, resumo: pd.DataFrame, ficheiro: Path, data_extracao: str):
    from openpyxl.styles import Alignment, Font, PatternFill

    largo = longo.pivot_table(index=["tema", "indicador_nome", "unidade", "indicador_codigo"],
                              columns="ano", values="valor", aggfunc="first").reset_index()
    largo.columns = [str(c) for c in largo.columns]
    leia = [
        ("Conjunto", "Indicadores de São Tomé e Príncipe — World Development Indicators (Banco Mundial)"),
        ("Fonte", "Banco Mundial, World Development Indicators, via API pública"),
        ("Link", "https://data.worldbank.org/country/sao-tome-and-principe"),
        ("Data de extração", data_extracao),
        ("Como foi feito", "python -m open_data_stp.banco_mundial (descarrega e organiza automaticamente)"),
        ("Folhas", "Indicadores: lista e último valor · Tabela: um indicador por linha, anos em colunas · Dados: formato longo"),
        ("Atenção", "Vários indicadores são estimativas modeladas pelo Banco Mundial ou outras agências; podem diferir dos números do INE"),
        ("Licença", "CC BY 4.0 (Banco Mundial). Cite: World Bank, World Development Indicators"),
    ]
    ficheiro.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ficheiro, engine="openpyxl") as xw:
        pd.DataFrame(leia, columns=["Campo", "Descrição"]).to_excel(xw, sheet_name="Leia-me", index=False)
        resumo.to_excel(xw, sheet_name="Indicadores", index=False)
        largo.to_excel(xw, sheet_name="Tabela", index=False)
        longo.to_excel(xw, sheet_name="Dados", index=False)
        for ws in xw.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="1F4E78")
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "A2" if ws.title != "Tabela" else "E2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 14
        for ws, larg in ((xw.book["Leia-me"], {"A": 20, "B": 110}),
                         (xw.book["Indicadores"], {"B": 50, "C": 28, "D": 22, "I": 40}),
                         (xw.book["Tabela"], {"A": 26, "B": 50, "C": 22, "D": 20}),
                         (xw.book["Dados"], {"B": 50, "C": 28, "D": 22, "G": 50})):
            for k, v in larg.items():
                ws.column_dimensions[k].width = v


def atualizar(raiz: Path = Path("."), sessao=None):
    """Descarrega tudo e grava em dados/brutos, dados/limpos e dados/excel."""
    hoje = date.today().isoformat()
    longo, brutos, falhas = obter_varios(sessao=sessao)
    if longo.empty:
        raise ErroAPI("Nenhum indicador foi descarregado. Verifique a ligação à internet.")
    longo.insert(len(longo.columns) - 1, "data_extracao", hoje)

    pb = raiz / "dados" / "brutos" / "banco_mundial"
    pl = raiz / "dados" / "limpos" / "banco_mundial"
    pb.mkdir(parents=True, exist_ok=True)
    pl.mkdir(parents=True, exist_ok=True)
    with open(pb / f"wdi_stp_{hoje}.json", "w", encoding="utf-8") as f:
        json.dump(brutos, f, ensure_ascii=False)

    resumo = resumo_indicadores(longo, falhas)
    longo.to_csv(pl / "wdi_stp.csv", index=False, encoding="utf-8", lineterminator="\n")
    resumo.to_csv(pl / "indicadores.csv", index=False, encoding="utf-8", lineterminator="\n")
    gravar_excel(longo, resumo, raiz / "dados" / "excel" / "banco_mundial_wdi.xlsx", hoje)
    return longo, resumo, falhas


if __name__ == "__main__":
    import sys

    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    longo, resumo, falhas = atualizar(raiz)
    print(f"\n{longo.indicador_codigo.nunique()} indicadores com dados, {len(longo)} valores.")
    if falhas:
        print("Sem dados:", ", ".join(falhas))
    print("Ficheiros gravados:")
    print("  brutos: dados/brutos/banco_mundial/ (JSON com a data de hoje)")
    print("  limpos: dados/limpos/banco_mundial/wdi_stp.csv e indicadores.csv")
    print("  Excel:  dados/excel/banco_mundial_wdi.xlsx")
