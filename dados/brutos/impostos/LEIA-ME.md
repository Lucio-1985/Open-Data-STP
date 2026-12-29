# Receitas fiscais: PDFs originais da Direção dos Impostos

Ficheiros descarregados a 29/12/2026 da secção **Transparência > Estatísticas > Receitas – Tabelas** do site da Direção dos Impostos:
https://www.impostos.b-software.st/index.php/transparencia/estatisticas/receitas-tabelas

Os ficheiros não foram alterados. Só o nome foi uniformizado; o nome original e o link de cada um estão em `fontes.csv`.

| Quadro | Ficheiros | Conteúdo | Inventário |
|---|---|---|---|
| Quadro de Receitas da Direção dos Impostos | `quadro_receitas_AAAA.pdf` (2017–2025, completo) | Receita cobrada por imposto, total anual e mês a mês | MEF-008 |
| Nível de Execução das Receitas | `nivel_execucao_receitas_AAAA.pdf` (2021–2025) | Orçamentado (OGE), executado e % de execução, por imposto e por mês | MEF-014 |

- Unidade: **dobras (STN)**.
- Todos os PDFs têm texto (não são digitalizados): não é preciso OCR.
- Formato dos números: 2021 usa ponto nos milhares (`358.124.618,00`); os anos seguintes usam espaço (`375 339 312`).
- Algumas percentagens de execução são muito altas (ex.: 71 640,68%) porque o valor orçamentado para o mês é quase zero. Não são erros de leitura.
- **Cuidado no ficheiro de 2024:** algumas linhas têm células vazias sem traço (ex.: a linha do IERS tem 12 valores em vez de 13, e várias linhas do Imposto sobre Consumo só têm 10 ou 11). Na extração, não basta ler os números por ordem: é preciso usar a posição das colunas.
- Para confirmar que um ficheiro não mudou, compare o `md5` em `fontes.csv`.

Fonte: Direção dos Impostos, Ministério da Economia e Finanças de São Tomé e Príncipe.
