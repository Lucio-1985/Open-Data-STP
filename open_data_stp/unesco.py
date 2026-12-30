"""Indicadores de educação de São Tomé e Príncipe no Instituto de Estatística da UNESCO (UIS).

API pública, sem chave:

    https://api.uis.unesco.org/api/public/data/indicators?indicator=<código>&geoUnit=STP

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.unesco

Grava em dados/brutos/unesco, dados/limpos/unesco e dados/excel/unesco.xlsx.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from . import _comum as C

API = "https://api.uis.unesco.org/api/public/data/indicators"
PAIS = "STP"

# código UIS -> (nome em português, tema, unidade)
INDICADORES = {
    # Conclusão e acesso
    "CR.1": ("Taxa de conclusão do ensino primário", "Educação", "%"),
    "CR.2": ("Taxa de conclusão do 1.º ciclo do secundário", "Educação", "%"),
    "CR.3": ("Taxa de conclusão do 2.º ciclo do secundário", "Educação", "%"),
    "ROFST.1.CP": ("Crianças fora da escola, idade do primário", "Educação", "%"),
    "ROFST.2.CP": ("Adolescentes fora da escola, idade do 1.º ciclo do secundário", "Educação", "%"),
    "GER.1": ("Taxa bruta de escolarização no primário", "Educação", "%"),
    "GER.2T3": ("Taxa bruta de escolarização no secundário", "Educação", "%"),
    "GER.5T8": ("Taxa bruta de escolarização no ensino superior", "Educação", "%"),
    # Qualidade e professores
    "PTRHC.1": ("Alunos por professor no primário", "Educação", "alunos"),
    "PTRHC.2T3": ("Alunos por professor no secundário", "Educação", "alunos"),
    "TRTP.1": ("Professores do primário com formação mínima exigida", "Educação", "%"),
    # Alfabetização
    "LR.AG15T99": ("Taxa de alfabetização de adultos (15+ anos)", "Educação", "%"),
    "LR.AG15T24": ("Taxa de alfabetização de jovens (15–24 anos)", "Educação", "%"),
    # Financiamento
    "XGDP.FSGOV": ("Despesa pública em educação", "Educação", "% do PIB"),
    "XGOVEXP.IMF": ("Despesa pública em educação", "Educação", "% da despesa pública total"),
}


def obter_json(codigo: str, pais: str = PAIS, sessao=None) -> dict:
    params = {"indicator": codigo, "geoUnit": pais, "indicatorMetadata": "false", "footnotes": "false"}
    resp = C.pedido(API, params, sessao)
    if not isinstance(resp, dict) or "records" not in resp:
        raise C.ErroAPI(f"{codigo}: resposta inesperada")
    return resp


def para_tabela(codigo: str, resp: dict) -> pd.DataFrame:
    nome, tema, unidade = INDICADORES.get(codigo, ("", "", ""))
    linhas = []
    for r in resp.get("records") or []:
        if r.get("value") is None or r.get("geoUnit") not in (None, PAIS):
            continue
        q = r.get("qualifier") or ""
        linhas.append({
            "indicador_codigo": codigo, "indicador_nome": nome, "tema": tema, "unidade": unidade,
            "desagregacao": "", "ano": int(r["year"]), "valor": round(float(r["value"]), 4),
            "limite_inferior": None, "limite_superior": None,
            "fonte_original": "UNESCO UIS" + (f" ({q})" if q else ""),
        })
    return pd.DataFrame(linhas, columns=C.COLUNAS) if linhas else C.tabela_vazia()


LEIA_ME = [
    ("Conjunto", "Indicadores de educação de São Tomé e Príncipe — Instituto de Estatística da UNESCO (UIS)"),
    ("Fonte", "UNESCO Institute for Statistics, UIS Data API"),
    ("Link", "https://databrowser.uis.unesco.org/"),
    ("Como foi feito", "python -m open_data_stp.unesco (descarrega e organiza automaticamente)"),
    ("Atenção", "Os dados da UIS vêm sobretudo do Ministério da Educação de STP e dos inquéritos (MICS, censos); alguns são estimativas da UIS"),
    ("Licença", "CC BY-SA 3.0 IGO (UNESCO). Cite: UNESCO Institute for Statistics"),
]


def atualizar(raiz: Path = Path("."), sessao=None):
    longo, brutos, falhas = C.obter_varios(INDICADORES, lambda c: obter_json(c, sessao=sessao), para_tabela)
    if longo.empty:
        raise C.ErroAPI("Nenhum indicador foi descarregado. Verifique a ligação à internet.")
    res = C.resumo(longo, INDICADORES, falhas)
    longo = C.gravar("unesco", longo, res, brutos, LEIA_ME, raiz)
    return longo, res, falhas


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    longo, res, falhas = atualizar(raiz)
    C.mensagem_final("unesco", longo, falhas)
