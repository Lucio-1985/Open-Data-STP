"""Indicadores de saúde de São Tomé e Príncipe no Observatório Global de Saúde da OMS (GHO).

API pública OData, sem chave:

    https://ghoapi.azureedge.net/api/<código>?$filter=SpatialDim eq 'STP'

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.oms

Grava em dados/brutos/oms, dados/limpos/oms e dados/excel/oms.xlsx.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from . import _comum as C

API = "https://ghoapi.azureedge.net/api/{codigo}"
PAIS = "STP"

# código -> (nome em português, tema, unidade)
INDICADORES = {
    # Esperança de vida e mortalidade
    "WHOSIS_000001": ("Esperança de vida à nascença", "Saúde", "anos"),
    "WHOSIS_000002": ("Esperança de vida saudável à nascença", "Saúde", "anos"),
    "MDG_0000000001": ("Mortalidade infantil", "Saúde", "por 1 000 nados-vivos"),
    "MDG_0000000007": ("Mortalidade de menores de 5 anos", "Saúde", "por 1 000 nados-vivos"),
    "MDG_0000000026": ("Mortalidade materna", "Saúde", "por 100 000 nados-vivos"),
    # Vacinação
    "WHS4_100": ("Cobertura vacinal DTP3 (1 ano)", "Saúde", "%"),
    "WHS8_110": ("Cobertura vacinal contra o sarampo, 1.ª dose (1 ano)", "Saúde", "%"),
    # Paludismo
    "MALARIA_CONF_CASES": ("Casos de paludismo confirmados", "Saúde", "casos"),
    "MALARIA_INDIG": ("Casos de paludismo autóctones", "Saúde", "casos"),
    "MALARIA_EST_INCIDENCE": ("Incidência estimada do paludismo", "Saúde", "por 1 000 pessoas em risco"),
    # Outras doenças
    "MDG_0000000020": ("Incidência da tuberculose", "Saúde", "por 100 000 habitantes"),
    "NCD_BMI_30C": ("Obesidade em adultos (IMC ≥ 30), padronizada por idade", "Saúde", "%"),
    # Sistema de saúde
    "UHC_INDEX_REPORTED": ("Índice de cobertura universal de saúde", "Saúde", "índice 0–100"),
    "HWF_0001": ("Médicos", "Saúde", "número"),
    "GHED_CHEGDP_SHA2011": ("Despesa corrente em saúde", "Saúde", "% do PIB"),
    "GHED_OOPSCHE_SHA2011": ("Pagamentos diretos das famílias", "Saúde", "% da despesa corrente em saúde"),
}

SEXO = {"SEX_BTSX": "Ambos os sexos", "SEX_MLE": "Homens", "SEX_FMLE": "Mulheres"}


def obter_json(codigo: str, pais: str = PAIS, sessao=None) -> list:
    url = API.format(codigo=codigo)
    params = {"$filter": f"SpatialDim eq '{pais}'"}
    regs = []
    while url:
        resp = C.pedido(url, params, sessao)
        if not isinstance(resp, dict) or "value" not in resp:
            raise C.ErroAPI(f"{codigo}: resposta inesperada")
        regs.extend(resp["value"])
        url = resp.get("@odata.nextLink")  # paginação OData (raramente usada)
        params = None
    return regs


def _desagregacao(r: dict) -> str:
    partes = []
    for k in ("Dim1", "Dim2", "Dim3"):
        v = r.get(k)
        if v:
            partes.append(SEXO.get(v, v))
    return " · ".join(partes)


def para_tabela(codigo: str, regs: list) -> pd.DataFrame:
    nome, tema, unidade = INDICADORES.get(codigo, ("", "", ""))
    linhas = []
    for r in regs:
        if r.get("NumericValue") is None or r.get("TimeDimType") not in (None, "YEAR"):
            continue
        try:
            ano = int(r.get("TimeDim"))
        except (TypeError, ValueError):
            continue
        linhas.append({
            "indicador_codigo": codigo, "indicador_nome": nome, "tema": tema, "unidade": unidade,
            "desagregacao": _desagregacao(r), "ano": ano, "valor": float(r["NumericValue"]),
            "limite_inferior": r.get("Low"), "limite_superior": r.get("High"),
            "fonte_original": r.get("DataSourceDim") or "OMS, Observatório Global de Saúde",
        })
    return pd.DataFrame(linhas, columns=C.COLUNAS) if linhas else C.tabela_vazia()


LEIA_ME = [
    ("Conjunto", "Indicadores de saúde de São Tomé e Príncipe — Observatório Global de Saúde (GHO) da OMS"),
    ("Fonte", "Organização Mundial da Saúde, API do GHO"),
    ("Link", "https://www.who.int/data/gho"),
    ("Como foi feito", "python -m open_data_stp.oms (descarrega e organiza automaticamente)"),
    ("Desagregação", "Muitos indicadores vêm por sexo (Ambos os sexos, Homens, Mulheres); use 'Ambos os sexos' para o total"),
    ("Limites", "limite_inferior e limite_superior são o intervalo de incerteza das estimativas da OMS"),
    ("Atenção", "Muitos valores são estimativas modeladas pela OMS; podem diferir dos números do Ministério da Saúde"),
    ("Licença", "CC BY-NC-SA 3.0 IGO (OMS). Cite: World Health Organization, Global Health Observatory"),
]


def atualizar(raiz: Path = Path("."), sessao=None):
    longo, brutos, falhas = C.obter_varios(INDICADORES, lambda c: obter_json(c, sessao=sessao), para_tabela)
    if longo.empty:
        raise C.ErroAPI("Nenhum indicador foi descarregado. Verifique a ligação à internet.")
    res = C.resumo(longo, INDICADORES, falhas)
    longo = C.gravar("oms", longo, res, brutos, LEIA_ME, raiz)
    return longo, res, falhas


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    longo, res, falhas = atualizar(raiz)
    C.mensagem_final("oms", longo, falhas)
