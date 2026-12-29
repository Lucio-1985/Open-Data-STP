"""Extração das receitas fiscais publicadas pela Direção dos Impostos de STP.

Lê os PDFs guardados em ``dados/brutos/impostos/`` e gera tabelas limpas:

* ``quadro_receitas``   – receita cobrada por imposto, mês a mês (2017–2025);
* ``nivel_execucao``    – orçamentado, executado e % de execução, mês a mês (2021–2025).

Os PDFs foram exportados de folhas de cálculo, por isso têm texto (não é preciso OCR).
Os números são lidos **pela posição das colunas**, e não pela ordem em que aparecem,
porque há células vazias sem traço (ex.: Quadro de Receitas de 2024).

Uso na linha de comandos (a partir da pasta do projeto)::

    python -m open_data_stp.impostos
"""
from __future__ import annotations

import re
import statistics
from pathlib import Path

import pandas as pd
import pdfplumber

MESES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
RE_NUM = re.compile(r"^-?[\d][\d .,]*$")


# --------------------------------------------------------------------------- leitura
def _tokens(page):
    """Junta os caracteres em blocos (palavras ou números completos) por linha.

    Um espaço dentro de um número (``1 387 872``) é estreito; o espaço entre colunas é largo.
    """
    # ignora texto na vertical (ex.: o ano escrito de lado na margem dos quadros de 2019–2024)
    chars = sorted((c for c in page.chars if c["text"].strip() and c.get("upright", True)), key=lambda c: c["top"])
    # agrupar caracteres em linhas: nova linha quando o topo se afasta mais de 2,5 pt da média da linha
    # retirar caracteres repetidos na mesma posição (texto "carregado" desenhado duas vezes, PDF de 2021)
    unicos, vistos = [], set()
    for c in chars:
        k = (c["text"], round(c["x0"], 1), round(c["top"], 1))
        if k not in vistos:
            vistos.add(k)
            unicos.append(c)
    chars = unicos
    grupos, medias = [], []
    for c in chars:
        if grupos and abs(c["top"] - medias[-1]) <= min(2.5, 0.45 * c["size"]):
            grupos[-1].append(c)
            medias[-1] = statistics.mean(x["top"] for x in grupos[-1])
        else:
            grupos.append([c])
            medias.append(c["top"])
    linhas = []
    for g in grupos:
        cs = sorted(g, key=lambda c: c["x0"])
        blocos, bloco = [], [cs[0]]
        for c in cs[1:]:
            gap = c["x0"] - bloco[-1]["x1"]
            if gap > 0.55 * c["size"]:
                blocos.append(_fecha(bloco))
                bloco = [c]
            elif gap > 0.15 * c["size"]:
                ant = bloco[-1]["text"][-1]
                if ant.isalpha() != c["text"].isdigit() or not (ant.isalpha() or c["text"].isalpha()):
                    bloco.append({**c, "text": " " + c["text"]})
                else:  # passagem de letras para algarismos (ou o inverso): é outra célula
                    blocos.append(_fecha(bloco))
                    bloco = [c]
            else:
                bloco.append(c)
        blocos.append(_fecha(bloco))
        linhas.append(_separa_colados(blocos))
    return linhas


def _separa_colados(blocos):
    """Separa designação e número que ficaram colados sem espaço (ex.: "...de Outrem549 251 507")."""
    out = []
    for b in blocos:
        m = re.match(r"^(.*[A-Za-zÀ-ÿ)])(\d{1,3}(?:[ .,]\d{3})+(?:,\d+)?)$", b["text"])
        if m:
            out.append({**b, "text": m.group(1), "x1": b["x0"] + 1})
            out.append({**b, "text": m.group(2), "x0": b["x1"] - 1})
        else:
            out.append(b)
    return out


def _fecha(bloco):
    return {
        "text": "".join(c["text"] for c in bloco),
        "x0": bloco[0]["x0"],
        "x1": bloco[-1]["x1"],
        "top": statistics.mean(c["top"] for c in bloco),
    }


def numero(txt: str):
    """Converte os vários formatos usados nos PDFs para float.

    ``543,394,227`` (2017–2020) · ``358.124.618,00`` (2021) · ``375 339 312`` e
    ``501 833 960,32`` (2022–2025) · ``101,79`` (percentagem) · ``-`` = 0.
    """
    t = txt.replace(" ", "").replace("\u00a0", "")
    if t in {"-", "–"}:
        return 0.0
    neg = t.startswith("-")
    t = t.lstrip("-")
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        t = t.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", t) else t.replace(",", ".")
    elif "." in t:
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
            t = t.replace(".", "")
    v = float(t)
    return -v if neg else v


def _e_numero(t):
    s = t["text"].strip()
    return s in {"-", "–"} or (RE_NUM.match(s) is not None and any(ch.isdigit() for ch in s))


def _colunas(linhas, x_min, n_esperado):
    """Encontra as colunas pelos limites direitos (x1) dos números, que estão alinhados à direita."""
    xs = sorted(t["x1"] for l in linhas for t in l if t["x0"] >= x_min and _e_numero(t) and t["text"].strip() not in {"-", "–"})
    for tol in range(3, 16):
        grupos = []
        for x in xs:
            if grupos and x - grupos[-1][-1] <= tol:
                grupos[-1].append(x)
            else:
                grupos.append([x])
        grupos = [g for g in grupos if len(g) >= 2]  # descartar ruído (valores isolados fora de coluna)
        cent = [statistics.median(g) for g in grupos]
        if len(cent) == n_esperado:
            return cent
    raise ValueError(f"esperava {n_esperado} colunas, encontrei {len(cent)}: {[round(c) for c in cent]}")


def _linhas_dados(linhas, x_min, colunas):
    """Devolve (codigo, designacao, {indice_coluna: valor}) para cada linha de dados."""
    out = []
    for l in linhas:
        texto = [t for t in l if t["x1"] < x_min - 2 or not _e_numero(t)]
        nums = [t for t in l if t not in texto]
        if not nums:
            continue
        # código: o último bloco só com algarismos antes da designação
        # (há algarismos soltos à esquerda em 2023 e 2024, que não fazem parte do código)
        cods = []
        while texto and re.fullmatch(r"[\d ]+", texto[0]["text"].strip()):
            cods.append(texto.pop(0)["text"].strip())
        codigo = cods[-1].replace(" ", "") if cods else ""
        desig = " ".join(t["text"].strip() for t in texto).strip()
        m = re.match(r"^(\d{5,})\s+(.*)$", desig)  # código colado à designação (2017, 2023)
        if m and not codigo:
            codigo, desig = m.group(1), m.group(2)
        if not desig or re.fullmatch(r"[\d ]+", desig):
            continue
        if not codigo and re.search(r"Designa|Exec|Orçament|Or çament|^\(|OGE|N[ÍI]VEL DE EXECU|QUADRO DE RECEITAS", desig):
            continue  # linhas do cabeçalho
        vals = {}
        for t in nums:
            ref = t["x1"] if t["text"].strip() not in {"-", "–"} else (t["x0"] + t["x1"]) / 2
            j = min(range(len(colunas)), key=lambda k: abs(colunas[k] - ref))
            vals[j] = numero(t["text"])
        out.append((codigo, re.sub(r"\s+", " ", desig), vals))
    return out


def _limpa_nome(s):
    s = s.replace("\u00ad", "")
    # juntar letras partidas na exportação de 2021 (ex.: "Designa ção", "Patrim ónio")
    s = re.sub(r"(\w) (ção|ções|ções|ónio|óveis|ólicas|ário|ários|ídicas|ória|órios|ência|ança|ária|árias|ão)\b", r"\1\2", s)
    return s.strip()


def _e_total(desig, codigo):
    d = desig.lower()
    return codigo == "" and re.search(r"\btotal\b", d) is not None and re.search(r"oge|exec", d) is None


# --------------------------------------------------------------------------- quadros
def ler_quadro_receitas(caminho: Path) -> pd.DataFrame:
    ano = int(re.search(r"20\d\d", caminho.name).group())
    regs = []
    with pdfplumber.open(caminho) as pdf:
        for p in pdf.pages:
            linhas = _tokens(p)
            soma = next(t for l in linhas for t in l if t["text"].strip().upper() == "SOMA")
            x_min = soma["x0"] - 40
            col = _colunas(linhas, x_min, 13)
            for ordem, (cod, desig, vals) in enumerate(_linhas_dados(linhas, x_min, col)):
                desig = _limpa_nome(desig)
                total = _e_total(desig, cod)
                n_tot = sum(r["codigo"].startswith("TOTAL") for r in regs if r["ano"] == ano)
                regs.append({
                    "ano": ano, "ordem": ordem,
                    "codigo": ("TOTAL" if n_tot == 0 else "TOTAL_RODAPE") if total else cod,
                    "designacao": ("Receita total" if n_tot == 0 else "Receita total (linha do fim do quadro)") if total else desig,
                    "soma_publicada": vals.get(0),
                    **{m: vals.get(i + 1) for i, m in enumerate(MESES)},
                })
    return pd.DataFrame(regs)


def ler_nivel_execucao(caminho: Path) -> pd.DataFrame:
    ano = int(re.search(r"20\d\d", caminho.name).group())
    regs = []
    with pdfplumber.open(caminho) as pdf:
        for p in pdf.pages:
            linhas = _tokens(p)
            oge = [t for l in linhas for t in l if re.fullmatch(r"OGE( ?\d\d)?", t["text"].strip())]
            if not oge:
                continue
            x_min = oge[0]["x0"] - 40
            col = _colunas(linhas, x_min, 2 + 12 * 3)
            for ordem, (cod, desig, vals) in enumerate(_linhas_dados(linhas, x_min, col)):
                desig = _limpa_nome(desig)
                total = _e_total(desig, cod)
                r = {"ano": ano, "ordem": ordem, "codigo": "TOTAL" if total else cod,
                     "designacao": "Receita total" if total else desig,
                     "oge_anual": vals.get(0), "pct_execucao_anual": vals.get(1)}
                for i, m in enumerate(MESES):
                    b = 2 + 3 * i
                    r[f"{m}_orc"], r[f"{m}_exec"], r[f"{m}_pct"] = vals.get(b), vals.get(b + 1), vals.get(b + 2)
                regs.append(r)
    return pd.DataFrame(regs)


# --------------------------------------------------------------------------- formato longo
def nivel_linha(codigo: str) -> str:
    """Nível da linha no quadro, para não somar grupos e detalhes ao mesmo tempo."""
    if codigo.startswith("TOTAL"):
        return "total"
    if len(codigo) >= 8:
        return "detalhe"
    if len(codigo) in (5, 6):
        return "subgrupo"
    return "grupo"


ID = ["ano", "ordem_no_quadro", "codigo", "designacao", "nivel"]


def _base(df):
    df = df.rename(columns={"ordem": "ordem_no_quadro"}).copy()
    df["nivel"] = df["codigo"].map(nivel_linha)
    return df


def quadro_anual(q):
    q = _base(q)
    q["soma_meses_dobras"] = q[MESES].sum(axis=1, min_count=1).round(2)
    q = q.rename(columns={"soma_publicada": "total_publicado_dobras"})
    return q[ID + ["total_publicado_dobras", "soma_meses_dobras"]]


def quadro_mensal(q):
    q = _base(q)
    l = q.melt(id_vars=ID, value_vars=MESES, var_name="m", value_name="valor_dobras")
    l["mes"] = l["m"].map({m: i + 1 for i, m in enumerate(MESES)})
    return l.sort_values(["ano", "ordem_no_quadro", "mes"])[["ano", "mes", "ordem_no_quadro", "codigo", "designacao", "nivel", "valor_dobras"]].reset_index(drop=True)


def execucao_anual(n):
    n = _base(n)
    n["orcamentado_soma_meses_dobras"] = n[[f"{m}_orc" for m in MESES]].sum(axis=1, min_count=1).round(2)
    n["executado_soma_meses_dobras"] = n[[f"{m}_exec" for m in MESES]].sum(axis=1, min_count=1).round(2)
    n = n.rename(columns={"oge_anual": "oge_dobras", "pct_execucao_anual": "pct_execucao_publicada"})
    return n[ID + ["oge_dobras", "orcamentado_soma_meses_dobras", "executado_soma_meses_dobras", "pct_execucao_publicada"]]


def execucao_mensal(n):
    n = _base(n)
    partes = []
    for i, m in enumerate(MESES):
        p = n[ID + [f"{m}_orc", f"{m}_exec", f"{m}_pct"]].copy()
        p.columns = ID + ["orcamentado_dobras", "executado_dobras", "pct_execucao_publicada"]
        p["mes"] = i + 1
        partes.append(p)
    l = pd.concat(partes)
    return l.sort_values(["ano", "ordem_no_quadro", "mes"])[["ano", "mes", "ordem_no_quadro", "codigo", "designacao", "nivel", "orcamentado_dobras", "executado_dobras", "pct_execucao_publicada"]].reset_index(drop=True)


def extrair(pasta_brutos: Path):
    q = pd.concat([ler_quadro_receitas(f) for f in sorted(pasta_brutos.glob("quadro_receitas_*.pdf"))], ignore_index=True)
    n = pd.concat([ler_nivel_execucao(f) for f in sorted(pasta_brutos.glob("nivel_execucao_receitas_*.pdf"))], ignore_index=True)
    return {
        "receitas_fiscais_mensal": quadro_mensal(q),
        "receitas_fiscais_anual": quadro_anual(q),
        "execucao_receitas_mensal": execucao_mensal(n),
        "execucao_receitas_anual": execucao_anual(n),
    }


def gravar(tabelas: dict, pasta_limpos: Path):
    """Grava cada tabela em CSV (UTF-8, separador vírgula, ponto decimal)."""
    pasta_limpos.mkdir(parents=True, exist_ok=True)
    for nome, df in tabelas.items():
        df.to_csv(pasta_limpos / f"{nome}.csv", index=False, encoding="utf-8")


def verificar(t: dict) -> pd.DataFrame:
    """Compara o executado do Nível de Execução com o Quadro de Receitas (mesmo ano, mês e código).

    As diferenças vêm dos próprios PDFs (ex.: julho de 2023 repete o valor de agosto no
    Nível de Execução); a extração lê os dois quadros tal como estão publicados.
    """
    q = t["receitas_fiscais_mensal"]
    e = t["execucao_receitas_mensal"]
    q = q[q.codigo != ""].groupby(["ano", "mes", "codigo"], as_index=False).agg(designacao=("designacao", "first"), quadro_receitas_dobras=("valor_dobras", "sum"))
    e = e[e.codigo != ""].groupby(["ano", "mes", "codigo"], as_index=False).agg(nivel_execucao_dobras=("executado_dobras", "sum"))
    j = q.merge(e, on=["ano", "mes", "codigo"]).dropna(subset=["quadro_receitas_dobras", "nivel_execucao_dobras"])
    j["diferenca_dobras"] = (j.quadro_receitas_dobras - j.nivel_execucao_dobras).round(2)
    return j[j.diferenca_dobras.abs() > 1].reset_index(drop=True)


LEIA_ME = [
    ("Conjunto", "Receitas fiscais de São Tomé e Príncipe (Direção dos Impostos)"),
    ("Fonte", "Direção dos Impostos, Ministério da Economia e Finanças: Transparência > Estatísticas > Receitas – Tabelas"),
    ("Link", "https://www.impostos.b-software.st/index.php/transparencia/estatisticas/receitas-tabelas"),
    ("Ficheiros originais", "dados/brutos/impostos/ (PDF, descarregados a 29/12/2026)"),
    ("Unidade", "Dobras (STN), valores correntes"),
    ("Período", "Receita cobrada: 2017–2025. Orçamentado e execução: 2021–2025"),
    ("Como foi feito", "Extração automática dos PDFs com open_data_stp/impostos.py, lendo os números pela posição das colunas"),
    ("Atenção 1", "Cada quadro mistura linhas de grupo e de detalhe: use a coluna 'nivel' e não some todas as linhas, para não contar duas vezes"),
    ("Atenção 2", "Os nomes e códigos dos impostos mudam entre anos (ex.: o IVA começa em junho de 2023)"),
    ("Atenção 3", "Os PDFs têm algumas incoerências entre si: ver a folha 'Verificacao'"),
    ("Atenção 4", "Célula com '-' no PDF = 0; célula vazia no PDF = vazia aqui"),
    ("Licença", "CC BY 4.0 (dados organizados por Open-Data-STP). Cite a fonte original"),
]

FOLHAS = {
    "receitas_fiscais_mensal": "Receitas_mensal",
    "receitas_fiscais_anual": "Receitas_anual",
    "execucao_receitas_mensal": "Execucao_mensal",
    "execucao_receitas_anual": "Execucao_anual",
}


def gravar_excel(t: dict, ficheiro: Path):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    ficheiro.parent.mkdir(parents=True, exist_ok=True)
    folhas = {FOLHAS[k]: v for k, v in t.items() if k in FOLHAS}
    folhas["Verificacao"] = verificar(t)
    with pd.ExcelWriter(ficheiro, engine="openpyxl") as xw:
        pd.DataFrame(LEIA_ME, columns=["Campo", "Descrição"]).to_excel(xw, sheet_name="Leia-me", index=False)
        for nome, df in folhas.items():
            df.to_excel(xw, sheet_name=nome, index=False)
        cab = PatternFill("solid", fgColor="1F4E78")
        for ws in xw.book.worksheets:
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = cab
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "A2"
            if ws.title != "Leia-me":
                ws.auto_filter.ref = ws.dimensions
            for j, col in enumerate(ws.iter_cols(min_row=1, max_row=min(ws.max_row, 200)), start=1):
                nome = str(col[0].value or "")
                largura = max(len(str(c.value or "")) for c in col)
                ws.column_dimensions[get_column_letter(j)].width = min(max(10, largura + 2), 70)
                if "dobras" in nome:
                    for c in ws.iter_cols(min_col=j, max_col=j, min_row=2):
                        for x in c:
                            x.number_format = "#,##0.00"
                elif nome.startswith("pct"):
                    for c in ws.iter_cols(min_col=j, max_col=j, min_row=2):
                        for x in c:
                            x.number_format = "0.00"
        xw.book["Leia-me"].column_dimensions["B"].width = 110


if __name__ == "__main__":
    import sys
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    t = extrair(raiz / "dados" / "brutos" / "impostos")
    gravar(t, raiz / "dados" / "limpos" / "impostos")
    verificar(t).to_csv(raiz / "dados" / "limpos" / "impostos" / "verificacao_quadro_vs_execucao.csv", index=False, encoding="utf-8")
    gravar_excel(t, raiz / "dados" / "excel" / "receitas_fiscais.xlsx")
    for nome, df in t.items():
        print(f"{nome}: {len(df)} linhas")
