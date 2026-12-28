# Open-Data-STP — Dados Abertos de São Tomé e Príncipe

Projeto para **reunir, organizar e facilitar o acesso aos dados públicos de São Tomé e Príncipe** — estatísticas, finanças públicas, energia e outros — num único ponto de acesso, com dados limpos e prontos a usar.

> Estado: **Fase 0 — preparação**. O projeto está a começar.

## About this project (English)

**Open-Data-STP** is an open-source initiative to **gather, organise and make accessible the public data of São Tomé and Príncipe** — official statistics, public finance, energy and more — in a single place, as clean, ready-to-use datasets.
It will provide an inventory of national and international data sources on São Tomé and Príncipe, cleaned data in open formats (CSV), a Python package for easy access, and a public dashboard with key indicators.
The data remains the property of the institutions that produce it; this project only makes it easier to find and use, always citing the original source.
The main documentation is in Portuguese. Contributions, suggestions and partnerships are welcome — please open an issue.

## Objetivo

Hoje, os dados públicos de São Tomé e Príncipe estão espalhados por vários sites, muitas vezes em PDF ou Excel, sem formato comum. Este projeto pretende:

1. **Inventariar** as fontes de dados existentes sobre STP (nacionais e internacionais);
2. **Recolher e limpar** esses dados, em formato aberto (CSV);
3. Disponibilizar um **pacote Python** para aceder aos dados de forma simples;
4. Publicar um **painel** com os principais indicadores.

Os dados continuam a pertencer às instituições que os produzem. Este projeto apenas facilita o acesso, citando sempre a fonte original.

## Estrutura do projeto

```
Open-Data-STP/
├── inventario/     → lista das fontes de dados de STP
├── dados/
│   ├── brutos/     → ficheiros originais (PDF, Excel), tal como vêm das fontes
│   └── limpos/     → dados tratados e padronizados (CSV)
├── open_data_stp/  → código do pacote Python
├── notebooks/      → testes e análises
├── painel/         → painel público (fase 4)
└── docs/           → documentação
```

## Fases

| Fase | Descrição | Estado |
|---|---|---|
| 0 | Preparação do projeto | 🟡 Em curso |
| 1 | Inventário das bases de dados de STP | ⚪ Por iniciar |
| 2 | Pacote Python — fontes internacionais (APIs) | ⚪ Por iniciar |
| 3 | Fontes nacionais (INE, BCSTP, Finanças) | ⚪ Por iniciar |
| 4 | Painel público | ⚪ Por iniciar |
| 5 | Parcerias e continuidade | ⚪ Por iniciar |

## Princípios

- Usar apenas dados **já públicos**;
- **Citar sempre a fonte** original;
- **Nunca** publicar dados individuais de pessoas ou empresas (segredo estatístico);
- Trabalhar **em complemento** ao Sistema Estatístico Nacional, nunca em substituição.

## Licença

- **Código**: licença MIT (ver `LICENSE`).
- **Inventário e dados tratados**: Creative Commons Atribuição 4.0 (CC BY 4.0) (ver `LICENSE-DADOS.md`), sem prejuízo das condições de uso definidas por cada fonte original.

## Autor

Lúcio Serôdio
