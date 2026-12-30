# Indicadores do Banco Mundial (WDI) para São Tomé e Príncipe

Gerado automaticamente por [`open_data_stp/banco_mundial.py`](../../../open_data_stp/banco_mundial.py), a partir da API pública do Banco Mundial (World Development Indicators).

## Como atualizar

```bash
pip install -r requirements.txt
python -m open_data_stp.banco_mundial
```

## Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `wdi_stp.csv` | Formato longo: uma linha por indicador e ano (`indicador_codigo`, `indicador_nome`, `tema`, `unidade`, `ano`, `valor`, `data_extracao`) |
| `indicadores.csv` | Uma linha por indicador: primeiro e último ano com dados, último valor |
| `../../excel/banco_mundial_wdi.xlsx` | As mesmas tabelas em Excel, mais uma folha com os anos em colunas |
| `../../brutos/banco_mundial/wdi_stp_AAAA-MM-DD.json` | Resposta original da API, guardada na data de cada extração |

## Indicadores

São cerca de 40 indicadores de economia, população, educação, saúde, emprego, energia, comunicações e ambiente. A lista (com o nome em português, o tema e a unidade) está no dicionário `INDICADORES` do script: para acrescentar um indicador, basta juntar uma linha com o código do Banco Mundial.

## Cuidados

- Muitos valores são **estimativas modeladas** pelo Banco Mundial ou por outras agências (OIT, OMS, UNESCO) e podem ser diferentes dos números do INE.
- Os valores em dólares são correntes; a taxa de câmbio vem do FMI.
- Fonte a citar: World Bank, World Development Indicators. Licença CC BY 4.0.
