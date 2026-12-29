# Inventário das fontes de dados de STP

Lista dos conjuntos de dados sobre São Tomé e Príncipe (Fase 1). **Cada linha é um conjunto de dados**, não uma instituição.

| Ficheiro | Para quê |
|---|---|
| `inventario_fontes.csv` | Versão principal (UTF-8, separador vírgula) |
| `inventario_fontes.xlsx` | Versão Excel, com folha *Leia-me* e menus de escolha |
| `listas.csv` | Valores permitidos nas colunas com lista fixa |

## Colunas

| Coluna | Grupo | O que é | Exemplo |
|---|---|---|---|
| `id` | A. Identificação | Código único do conjunto de dados: sigla da instituição + número | INE-001 |
| `nome` | A. Identificação | Nome do conjunto de dados | Índice de Preços no Consumidor |
| `descricao` | A. Identificação | Uma frase sobre o que contém | Variação mensal dos preços ao consumidor |
| `instituicao` | B. Origem | Instituição que produz os dados (sigla) | INE |
| `tipo_fonte` | B. Origem | Fonte nacional ou internacional | Nacional |
| `link` | B. Origem | Endereço onde os dados estão publicados | https://www.ine.st/... |
| `tema` | C. Conteúdo | Área temática (lista fixa) | Preços |
| `periodo_inicio` | C. Conteúdo | Primeiro ano disponível | 2010 |
| `periodo_fim` | C. Conteúdo | Último ano disponível | 2026 |
| `frequencia` | C. Conteúdo | Frequência de publicação (lista fixa) | Mensal |
| `nivel_geografico` | C. Conteúdo | Nível de detalhe geográfico (lista fixa) | Nacional |
| `formato` | D. Acesso | Formato em que os dados estão publicados (lista fixa) | PDF |
| `acesso` | D. Acesso | Facilidade de acesso: Fácil (API), Médio (Excel/CSV), Difícil (PDF) | Difícil (PDF) |
| `licenca_uso` | D. Acesso | Condições de uso indicadas pela fonte, se existirem | Não indicada |
| `ultima_atualizacao_fonte` | E. Estado | Data da publicação mais recente na fonte (AAAA-MM ou AAAA-MM-DD) | 2026-11 |
| `data_verificacao` | E. Estado | Data em que o projeto confirmou o link (AAAA-MM-DD) | 2026-12-28 |
| `prioridade` | E. Estado | Prioridade para recolha nas fases 2 e 3 (lista fixa) | Alta |
| `estado_projeto` | E. Estado | Em que ponto está este conjunto de dados no projeto (lista fixa) | Inventariado |
| `observacoes` | E. Estado | Notas livres | Os PDF mudam de formato em 2020 |

## Regras

- Nomes de colunas sem acentos nem espaços.
- Colunas com lista fixa: usar só os valores de `listas.csv`.
- Datas no formato AAAA-MM-DD.
