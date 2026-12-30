# Indicadores de saúde da OMS (GHO) para São Tomé e Príncipe

Gerado automaticamente por [`open_data_stp/oms.py`](../../../open_data_stp/oms.py).

## Como atualizar

```bash
python -m open_data_stp.oms
```

Ou todas as fontes com API de uma vez: `python -m open_data_stp.atualizar`.

## Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `oms_stp.csv` | Formato longo: `indicador_codigo`, `indicador_nome`, `tema`, `unidade`, `desagregacao`, `ano`, `valor`, `limite_inferior`, `limite_superior`, `fonte_original`, `data_extracao` |
| `indicadores.csv` | Uma linha por indicador: período coberto e último valor |
| `../../excel/oms.xlsx` | As mesmas tabelas em Excel, mais uma folha com os anos em colunas |
| `../../brutos/oms/oms_stp_AAAA-MM-DD.json` | Resposta original da API, por data de extração |

## Indicadores

16 indicadores: esperança de vida (total e saudável), mortalidade infantil, de menores de 5 anos e materna, vacinação (DTP3 e sarampo), paludismo (casos confirmados, autóctones, incidência), tuberculose, obesidade, índice de cobertura universal de saúde, médicos e despesa em saúde.

Muitos indicadores vêm por sexo: a coluna `desagregacao` diz `Ambos os sexos`, `Homens` ou `Mulheres`. `limite_inferior` e `limite_superior` são o intervalo de incerteza das estimativas.

## Cuidados

Muitos valores são **estimativas modeladas** pela OMS e podem diferir dos números do Ministério da Saúde (por exemplo, os casos de paludismo do programa nacional). Licença CC BY-NC-SA 3.0 IGO: uso **não comercial**, com citação.
