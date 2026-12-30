# Open-Data-STP — Dados Abertos de São Tomé e Príncipe

Projeto para **reunir, organizar e facilitar o acesso aos dados públicos de São Tomé e Príncipe** — estatísticas, finanças públicas, energia e outros — num único ponto de acesso, com dados limpos e prontos a usar.

> Estado: **Fase 1 concluída** (144 fontes inventariadas em [`inventario/`](inventario/)). **Fase 2 concluída**: 5 APIs internacionais (Banco Mundial, FMI, OMS, UNESCO, ONU).
> Dados limpos: **receitas fiscais 2017–2025** em [`dados/limpos/impostos/`](dados/limpos/impostos/) e **comércio externo mensal 2023–2025** em [`dados/limpos/aga/`](dados/limpos/aga/).

## About this project (English)

**Open-Data-STP** is an open-source initiative to **gather, organise and make accessible the public data of São Tomé and Príncipe** — official statistics, public finance, energy and more — in a single place, as clean, ready-to-use datasets.
It will provide an inventory of national and international data sources on São Tomé and Príncipe, cleaned data in open formats (CSV and Excel), a Python package for easy access, and a public dashboard with key indicators.
The data remains the property of the institutions that produce it; this project only makes it easier to find and use, always citing the original source.
The main documentation is in Portuguese. Contributions, suggestions and partnerships are welcome — please open an issue.

## Objetivo

Hoje, os dados públicos de São Tomé e Príncipe estão espalhados por vários sites, muitas vezes em PDF ou Excel, sem formato comum. Este projeto pretende:

1. **Inventariar** as fontes de dados existentes sobre STP (nacionais e internacionais);
2. **Recolher e limpar** esses dados, em CSV e em Excel;
3. Disponibilizar um **pacote Python** para aceder aos dados de forma simples;
4. Publicar um **painel** com os principais indicadores.

Os dados continuam a pertencer às instituições que os produzem. Este projeto apenas facilita o acesso, citando sempre a fonte original.

## Estrutura do projeto

```
Open-Data-STP/
├── inventario/     → lista das fontes de dados de STP
├── dados/
│   ├── brutos/     → ficheiros originais (PDF, Excel), tal como vêm das fontes
│   ├── limpos/     → dados tratados e padronizados (CSV)
│   └── excel/      → os mesmos dados em Excel (.xlsx)
├── open_data_stp/  → código do pacote Python
├── notebooks/      → testes e análises
├── painel/         → painel público (fase 4)
└── docs/           → documentação
```

## Formatos dos dados

Os dados tratados estão disponíveis em **dois formatos**, com o mesmo conteúdo:

| Formato | Para quem | Onde |
|---|---|---|
| **Excel (.xlsx)** | Quem trabalha no Excel: abre com duplo clique, sem configurar nada | `dados/excel/` |
| **CSV** | Quem usa Python, R, Power BI ou outras ferramentas de análise | `dados/limpos/` |

O **CSV é a versão principal**. Os ficheiros Excel são criados automaticamente a partir dele, por isso os dois têm sempre os mesmos dados.

Cada ficheiro Excel tem uma folha **"Leia-me"** com a fonte dos dados, a data da última atualização e o significado de cada coluna.

> **Porquê o Excel?** Ao abrir um CSV diretamente no Excel em português, os dados podem aparecer todos numa só coluna, ou com números errados, por causa da vírgula decimal. O ficheiro Excel evita esse problema.

## Fases

| Fase | Descrição | Estado |
|---|---|---|
| 0 | Preparação do projeto | ✅ Concluída |
| 1 | Inventário das bases de dados de STP | ✅ Concluída (144 fontes; os pontos «a confirmar» são resolvidos ao recolher cada fonte) |
| 2 | Pacote Python — fontes internacionais (APIs) | ✅ Concluída: Banco Mundial, FMI, OMS, UNESCO, ONU (ODS) — 108 indicadores; atualizar tudo com `python -m open_data_stp.atualizar` |
| 3 | Fontes nacionais (INE, BCSTP, Finanças) | 🟡 Em curso: receitas fiscais 2017–2025 e comércio externo 2023–2025 já disponíveis |
| 4 | Painel público | ⚪ Por iniciar |
| 5 | Parcerias e continuidade | ⚪ Por iniciar |

## Princípios

- Usar dados **já públicos**, ou dados **cedidos oficialmente** pelas instituições, com autorização por escrito;
- **Citar sempre a fonte** original;
- **Nunca** publicar dados individuais de pessoas ou empresas (segredo estatístico);
- Trabalhar **em complemento** ao Sistema Estatístico Nacional, nunca em substituição.

## Proteção de dados pessoais

O projeto segue a Lei n.º 03/2016 (proteção de dados pessoais) de São Tomé e Príncipe e as orientações da Agência Nacional de Proteção de Dados Pessoais (ANPDP).

1. **Só se publicam números agregados**: totais e médias por ano, mês, distrito, sexo, idade, atividade ou tipo. Nunca registos de pessoas: nomes, números de identificação, moradas, processos individuais.
2. **Células pequenas**: quando um total corresponde a muito poucas pessoas (menos de 5), e alguém as poderia identificar (por exemplo, num distrito pequeno), o valor é juntado a outra categoria ou substituído por `<5`.
3. **Dados sensíveis** (saúde, justiça, reclusos, migração, registo civil): mesmo agregados, só se publicam se a instituição de origem os publicar ou autorizar.
4. **Dados recebidos com registos individuais** nunca são guardados no repositório: são agregados fora dele e só o resultado entra em `dados/`.
5. Quem encontrar no repositório um dado que identifique uma pessoa deve avisar o autor, para ser retirado de imediato.

## Licença

- **Código**: licença MIT (ver `LICENSE`).
- **Inventário e dados tratados**: Creative Commons Atribuição 4.0 (CC BY 4.0) (ver `LICENSE-DADOS.md`), sem prejuízo das condições de uso definidas por cada fonte original.

## Autor

Lúcio Serôdio
