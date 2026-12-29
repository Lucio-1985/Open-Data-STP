# Receitas fiscais de São Tomé e Príncipe: dados limpos

Tabelas extraídas dos PDFs da Direção dos Impostos guardados em [`dados/brutos/impostos/`](../../brutos/impostos/).
A mesma informação está em Excel em [`dados/excel/receitas_fiscais.xlsx`](../../excel/receitas_fiscais.xlsx).

**Unidade:** dobras (STN), valores correntes. **Fonte:** Direção dos Impostos, Ministério da Economia e Finanças.

## Ficheiros

| Ficheiro | Conteúdo | Período | Linhas |
|---|---|---|---|
| `receitas_fiscais_mensal.csv` | Receita cobrada por imposto e por mês | 2017–2025 | 3 660 |
| `receitas_fiscais_anual.csv` | Total anual publicado e soma dos 12 meses | 2017–2025 | 305 |
| `execucao_receitas_mensal.csv` | Orçamentado, executado e % de execução, por imposto e por mês | 2021–2025 | 2 292 |
| `execucao_receitas_anual.csv` | OGE anual, soma dos meses e % de execução anual | 2021–2025 | 191 |
| `verificacao_quadro_vs_execucao.csv` | Casos em que os dois quadros dão valores diferentes para o mesmo mês | 2022–2024 | 58 |

## Colunas

| Coluna | Significado |
|---|---|
| `ano`, `mes` | Ano e mês (1 = janeiro) |
| `ordem_no_quadro` | Posição da linha no PDF original (para manter a ordem do quadro) |
| `codigo` | Código da receita no PDF. `TOTAL` = receita total; `TOTAL_RODAPE` = total repetido no fim do quadro (2020–2022) |
| `designacao` | Nome do imposto, como está no PDF |
| `nivel` | `total`, `grupo` (código de 4 algarismos ou sem código), `subgrupo` (5–6) ou `detalhe` (8) |
| `valor_dobras` | Receita cobrada |
| `orcamentado_dobras`, `executado_dobras` | Valor previsto no OGE para o mês e valor cobrado |
| `pct_execucao_publicada` | Percentagem de execução tal como está no PDF |

## Cuidados

- **Não some todas as linhas.** Cada quadro tem grupos e detalhes (ex.: "IVA" e, por baixo, "IVA – Importação" e "IVA – Interno"). Use a coluna `nivel`, ou use só a linha `TOTAL`.
- **Os impostos mudam ao longo do tempo.** O IVA começa em junho de 2023, e os códigos e nomes de 2017–2018 são diferentes dos anos seguintes.
- **`-` no PDF = 0. Célula vazia no PDF = vazia aqui.**
- **Percentagens muito altas** (ex.: 71 640%) aparecem quando o valor orçamentado do mês é quase zero. Estão assim no PDF.
- **Os PDFs têm algumas incoerências**, que foram mantidas tal como publicadas:
  - em 2022, o total do cabeçalho (867 968 321) é diferente do total do rodapé (867 617 062), por causa de maio;
  - no Nível de Execução de 2023, julho repete o valor de agosto em vários impostos;
  - em 2023–2025, o total do IVA não é exatamente a soma de "Importação" + "Interno";
  - em 2024 e 2025, a soma dos orçamentos mensais nem sempre bate com o OGE anual.
  O ficheiro `verificacao_quadro_vs_execucao.csv` lista os 58 meses em que o Quadro de Receitas e o Nível de Execução não coincidem.

## Verificação feita

1. Em todas as 302 linhas com total publicado, a soma dos 12 meses bate com o total (diferença máxima: 7 dobras, por arredondamento no PDF).
2. Nas 177 linhas com OGE, a % de execução anual recalculada é igual à publicada.
3. Em 2 078 de 2 136 casos (97%), o executado do Nível de Execução é igual ao do Quadro de Receitas para o mesmo imposto e mês. As diferenças restantes estão nos próprios PDFs.

## Como voltar a gerar

```bash
pip install -r requirements.txt
python -m open_data_stp.impostos
```
