"""Atualiza de uma só vez todas as fontes internacionais com API.

Uso (a partir da pasta do projeto)::

    python -m open_data_stp.atualizar

Corre, por esta ordem: Banco Mundial, FMI, OMS, UNESCO e ONU (ODS).
Se uma fonte falhar (por exemplo, por falta de ligação), as outras continuam.
"""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

from . import banco_mundial, fmi, oms, onu, unesco

FONTES = [("Banco Mundial", banco_mundial), ("FMI", fmi), ("OMS", oms), ("UNESCO", unesco), ("ONU (ODS)", onu)]


def main(raiz: Path = Path(".")):
    resultado = []
    for nome, mod in FONTES:
        print(f"\n===== {nome} =====")
        try:
            longo, _, falhas = mod.atualizar(raiz)
            resultado.append((nome, longo.indicador_codigo.nunique(), len(longo), len(falhas), "ok"))
        except Exception as e:  # noqa: BLE001 — uma fonte não deve parar as outras
            traceback.print_exc()
            resultado.append((nome, 0, 0, 0, f"ERRO: {e}"))
    print("\n===== Resumo =====")
    print(f"{'Fonte':14s} {'indicadores':>11s} {'valores':>8s} {'sem dados':>9s}  estado")
    for nome, ind, val, fal, est in resultado:
        print(f"{nome:14s} {ind:11d} {val:8d} {fal:9d}  {est}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("."))
