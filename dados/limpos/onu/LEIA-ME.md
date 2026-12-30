# Indicadores dos ODS (Nações Unidas) para São Tomé e Príncipe

Gerado automaticamente por [`open_data_stp/onu.py`](../../../open_data_stp/onu.py).

## Como atualizar

```bash
python -m open_data_stp.onu
```

Ou todas as fontes com API de uma vez: `python -m open_data_stp.atualizar`.

## Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `onu_stp.csv` | Formato longo: `indicador_codigo`, `indicador_nome`, `tema`, `unidade`, `desagregacao`, `ano`, `valor`, `limite_inferior`, `limite_superior`, `fonte_original`, `data_extracao` |
| `indicadores.csv` | Uma linha por indicador: período coberto e último valor |
| `../../excel/onu.xlsx` | As mesmas tabelas em Excel, mais uma folha com os anos em colunas |
| `../../brutos/onu/onu_stp_AAAA-MM-DD.json` | Resposta original da API, por data de extração |

## Indicadores

20 séries dos Objetivos de Desenvolvimento Sustentável: pobreza, proteção social, subalimentação, saúde materna e infantil, conclusão escolar, mulheres no parlamento, água, saneamento, eletricidade, desemprego, jovens NEET, internet, áreas protegidas, homicídios e registo de nascimentos. O nome de cada série começa pelo número do indicador ODS (ex.: [16.9.1]).

`desagregacao` vazia = total; algumas séries vêm por sexo, idade, local ou nível de ensino.

## Cuidados

Cada série é compilada pela agência responsável (OMS, UNICEF, OIT, UIT…): ver `fonte_original`.
