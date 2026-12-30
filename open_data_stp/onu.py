"""Indicadores dos Objetivos de Desenvolvimento Sustentável (ODS) para São Tomé e Príncipe.

Base de dados global dos ODS da Divisão de Estatística das Nações Unidas (UNSD). API pública, sem chave:

    https://unstats.un.org/sdgapi/v1/sdg/Series/Data?seriesCode=<código>&areaCode=678

(678 é o código M49 de São Tomé e Príncipe.)

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.onu

Grava em dados/brutos/onu, dados/limpos/onu e dados/excel/onu.xlsx.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from . import _comum as C

API = "https://unstats.un.org/sdgapi/v1/sdg/Series/Data"
AREA = "678"  # M49 de São Tomé e Príncipe

# código da série -> (nome em português, tema, unidade)   [ODS entre parênteses retos]
INDICADORES = {
    "SI_POV_DAY1": ("[1.1.1] População abaixo da linha internacional de pobreza", "Condições de vida e pobreza", "%"),
    "SI_COV_BENFTS": ("[1.3.1] População coberta por pelo menos uma prestação social", "Condições de vida e pobreza", "%"),
    "SN_ITK_DEFC": ("[2.1.1] Prevalência da subalimentação", "Condições de vida e pobreza", "%"),
    "SH_STA_STNT": ("[2.2.1] Atraso de crescimento em menores de 5 anos", "Saúde", "%"),
    "SH_STA_MORT": ("[3.1.1] Mortalidade materna", "Saúde", "por 100 000 nados-vivos"),
    "SH_STA_BRTC": ("[3.1.2] Partos assistidos por pessoal de saúde qualificado", "Saúde", "%"),
    "SH_DYN_MORT": ("[3.2.1] Mortalidade de menores de 5 anos", "Saúde", "por 1 000 nados-vivos"),
    "SH_DYN_NMRT": ("[3.2.2] Mortalidade neonatal", "Saúde", "por 1 000 nados-vivos"),
    "SE_TOT_CPLR": ("[4.1.2] Taxa de conclusão (por nível de ensino)", "Educação", "%"),
    "SG_GEN_PARL": ("[5.5.1] Mulheres no parlamento nacional", "Género e inclusão", "% dos lugares"),
    "SP_ACS_BSRVH2O": ("[1.4.1] População com serviço básico de água potável", "Condições de vida e pobreza", "%"),
    "SH_SAN_SAFE": ("[6.2.1] População com saneamento gerido de forma segura", "Condições de vida e pobreza", "%"),
    "EG_ACS_ELEC": ("[7.1.1] População com acesso à eletricidade", "Energia", "%"),
    "SL_TLF_UEM": ("[8.5.2] Taxa de desemprego", "Emprego", "%"),
    "SL_TLF_NEET": ("[8.6.1] Jovens que não estudam, não trabalham nem estão em formação", "Emprego", "%"),
    "IT_USE_ii99": ("[17.6.1] Utilizadores de internet", "Transportes e comunicações", "% da população"),
    "ER_PTD_TERR": ("[15.1.2] Áreas importantes para a biodiversidade terrestre protegidas", "Ambiente e clima", "%"),
    "ER_MRN_MPA": ("[14.5.1] Áreas importantes para a biodiversidade marinha protegidas", "Ambiente e clima", "%"),
    "VC_IHR_PSRC": ("[16.1.1] Vítimas de homicídio intencional", "Governação", "por 100 000 habitantes"),
    "SG_REG_BRTH": ("[16.9.1] Crianças menores de 5 anos com nascimento registado", "População e demografia", "%"),
}

# dimensões que não interessam para a desagregação (são técnicas)
IGNORAR_DIMS = {"Reporting Type", "Nature"}
TRADUZ = {"BOTHSEX": "Ambos os sexos", "MALE": "Homens", "FEMALE": "Mulheres",
          "ALLAREA": "", "URBAN": "Urbano", "RURAL": "Rural"}


def obter_json(codigo: str, area: str = AREA, sessao=None) -> list:
    regs, pagina = [], 1
    while True:
        params = {"seriesCode": codigo, "areaCode": area, "pageSize": 1000, "page": pagina}
        resp = C.pedido(API, params, sessao)
        if not isinstance(resp, dict) or "data" not in resp:
            raise C.ErroAPI(f"{codigo}: resposta inesperada")
        regs.extend(resp.get("data") or [])
        if pagina >= int(resp.get("totalPages") or 1):
            break
        pagina += 1
    return regs


def _desagregacao(r: dict) -> str:
    partes = []
    for k, v in sorted((r.get("dimensions") or {}).items()):
        if k in IGNORAR_DIMS or v in (None, "", "_T"):
            continue
        t = TRADUZ.get(v, f"{k}: {v}" if k not in ("Sex", "Location") else v)
        if t:
            partes.append(t)
    return " · ".join(partes)


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def para_tabela(codigo: str, regs: list) -> pd.DataFrame:
    nome, tema, unidade = INDICADORES.get(codigo, ("", "", ""))
    linhas = []
    for r in regs:
        v = _num(r.get("value"))
        ano = _num(r.get("timePeriodStart"))
        if v is None or ano is None or str(r.get("geoAreaCode")) not in (AREA, "None"):
            continue
        desag = _desagregacao(r)
        if desag == "Ambos os sexos":
            desag = ""
        linhas.append({
            "indicador_codigo": codigo, "indicador_nome": nome, "tema": tema, "unidade": unidade,
            "desagregacao": desag, "ano": int(ano), "valor": v,
            "limite_inferior": _num(r.get("lowerBound")), "limite_superior": _num(r.get("upperBound")),
            "fonte_original": (r.get("source") or "")[:200],
        })
    df = pd.DataFrame(linhas, columns=C.COLUNAS) if linhas else C.tabela_vazia()
    # a mesma observação pode vir repetida (por exemplo, com tipos de relatório diferentes)
    return df.drop_duplicates(subset=["indicador_codigo", "desagregacao", "ano"]).reset_index(drop=True)


LEIA_ME = [
    ("Conjunto", "Indicadores dos ODS para São Tomé e Príncipe — Base de dados global dos ODS (Nações Unidas)"),
    ("Fonte", "Divisão de Estatística das Nações Unidas (UNSD), SDG Global Database, API"),
    ("Link", "https://unstats.un.org/sdgs/dataportal"),
    ("Como foi feito", "python -m open_data_stp.onu (descarrega e organiza automaticamente)"),
    ("Nomes", "O número entre parênteses retos é o indicador ODS (ex.: [3.1.1] = mortalidade materna)"),
    ("Desagregação", "Vazio = total; alguns indicadores vêm também por sexo, idade, local (urbano/rural) ou nível de ensino"),
    ("Atenção", "Cada série é compilada pela agência responsável (OMS, UNICEF, OIT, UIT...); a coluna fonte_original diz qual"),
    ("Licença", "Uso livre com citação da fonte: United Nations, Global SDG Indicators Database"),
]


def atualizar(raiz: Path = Path("."), sessao=None):
    longo, brutos, falhas = C.obter_varios(INDICADORES, lambda c: obter_json(c, sessao=sessao), para_tabela)
    if longo.empty:
        raise C.ErroAPI("Nenhum indicador foi descarregado. Verifique a ligação à internet.")
    res = C.resumo(longo, INDICADORES, falhas)
    longo = C.gravar("onu", longo, res, brutos, LEIA_ME, raiz)
    return longo, res, falhas


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    longo, res, falhas = atualizar(raiz)
    C.mensagem_final("onu", longo, falhas)
