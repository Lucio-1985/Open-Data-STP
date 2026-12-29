# Comércio externo mensal de STP (AGA): dados limpos

Fonte: painel da página inicial da Autoridade Geral Aduaneira, https://aga.st. Originais em [`dados/brutos/aga/`](../../brutos/aga/).
Excel: [`dados/excel/comercio_externo_aga.xlsx`](../../excel/comercio_externo_aga.xlsx).

**Unidade:** euros (EUR), valores correntes. **Período:** janeiro de 2023 a setembro de 2025.

| Ficheiro | Conteúdo |
|---|---|
| `comercio_externo_mensal.csv` | Uma linha por mês: `exportacao_eur`, `importacao_eur`, `volume_global_eur`, `balanco_comercial_eur` |
| `comercio_externo_anual.csv` | Soma por ano e número de meses com dados (2025 tem só 9) |

## Verificação

- Nos 33 meses, volume global = exportação + importação e balanço = exportação − importação, sem nenhuma diferença.
- Os totais anuais batem com os números grandes do topo do painel: 2024 (23 M, 171 M, 195 M, −148 M) e 2025 até setembro (19 M, 130 M, 149 M, −111 M).

## Cuidados

- São os valores do painel do site, não um relatório oficial: a AGA pode revê-los.
- 2025 tem só janeiro a setembro: não compare o total de 2025 com os anos completos.
- Para voltar a gerar: `python -m open_data_stp.aga`.
