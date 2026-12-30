# Indicadores do FMI para São Tomé e Príncipe

Gerado automaticamente por [`open_data_stp/fmi.py`](../../../open_data_stp/fmi.py), a partir da API pública DataMapper do FMI.

## Como atualizar

```bash
python -m open_data_stp.fmi
```

## Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `fmi_stp.csv` | Formato longo: `indicador_codigo`, `indicador_nome`, `tema`, `unidade`, `ano`, `valor`, `tipo` (observado/estimado ou projeção), `fonte_fmi` (edição), `data_extracao` |
| `indicadores.csv` | Uma linha por indicador: edição da fonte, primeiro ano de projeção, último valor observado |
| `../../excel/fmi.xlsx` | As mesmas tabelas em Excel; na folha "Tabela" os anos de projeção estão a cinzento |
| `../../brutos/fmi/fmi_stp_AAAA-MM-DD.json` | Resposta original da API (parte de STP), por data de extração |

## Indicadores (18)

- **World Economic Outlook**: crescimento do PIB, PIB em dólares e por habitante, inflação média e de fim de período, balança corrente, saldo orçamental, dívida pública, população, desemprego.
- **Perspetivas Económicas Regionais (África Subsariana)**: saldo orçamental **com e sem donativos**, receita sem donativos, despesa, dívida pública, balança corrente.

Primeira extração (30/12/2026): 18 indicadores, 712 valores, dos quais 78 de projeção. As séries do WEO vão de 1980 a 2031 (projeções a partir de 2026); as das Perspetivas Regionais têm 24 anos (projeções 2026–2027). As séries históricas de finanças públicas do FMI (receita, despesa, saldo primário, dívida) não têm dados para STP e foram retiradas.

## Cuidados

- **Projeções**: os anos a partir do ano de projeção indicado pelo FMI são previsões, não dados. Use a coluna `tipo`.
- O FMI **revê** as séries em cada edição (abril e outubro): o mesmo ano pode mudar de uma edição para outra. Por isso guardamos a data de extração e a edição (`fonte_fmi`).
- Os números do FMI podem diferir dos do Ministério das Finanças (por exemplo, por diferenças de cobertura das administrações públicas ou de base de cálculo do PIB).
- Fonte a citar: International Monetary Fund, World Economic Outlook / DataMapper.
