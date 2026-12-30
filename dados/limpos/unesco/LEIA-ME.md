# Indicadores de educação da UNESCO (UIS) para São Tomé e Príncipe

Gerado automaticamente por [`open_data_stp/unesco.py`](../../../open_data_stp/unesco.py).

## Como atualizar

```bash
python -m open_data_stp.unesco
```

Ou todas as fontes com API de uma vez: `python -m open_data_stp.atualizar`.

## Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `unesco_stp.csv` | Formato longo: `indicador_codigo`, `indicador_nome`, `tema`, `unidade`, `desagregacao`, `ano`, `valor`, `limite_inferior`, `limite_superior`, `fonte_original`, `data_extracao` |
| `indicadores.csv` | Uma linha por indicador: período coberto e último valor |
| `../../excel/unesco.xlsx` | As mesmas tabelas em Excel, mais uma folha com os anos em colunas |
| `../../brutos/unesco/unesco_stp_AAAA-MM-DD.json` | Resposta original da API, por data de extração |

## Indicadores

15 indicadores: taxas de conclusão (primário e secundário), crianças fora da escola, escolarização do primário ao superior, alunos por professor, professores com formação, alfabetização de adultos e jovens, despesa pública em educação.

Sem desagregações (coluna `desagregacao` vazia).

## Cuidados

Os dados vêm sobretudo do Ministério da Educação e dos inquéritos; alguns são estimativas da UIS. Licença CC BY-SA 3.0 IGO.
