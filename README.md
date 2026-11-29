# Projeto Acidentes de Trabalho

Análise de dados públicos federais sobre acidentes de trabalho, com tratamento em Python e um protótipo no Power BI.

- [Escopo, fontes e registro de decisões](docs/projeto.md)
- [Dados do protótipo em CSV](data/aeps_2025_partes_corpo.csv)
- [Projeto Power BI](powerbi/Acidentes%20de%20Trabalho.pbip)

## Abrir o relatório

Abra `powerbi/Acidentes de Trabalho.pbip` no Power BI Desktop. Em uma cópia recém-clonada, escolha **Início → Atualizar** para carregar a amostra no modelo. O projeto inclui os dados agregados de 2025 e o visual Deneb é resolvido pelo AppSource. Use o seletor **Motivo** e clique em uma região da silhueta para filtrar a tabela de partes atingidas.

## Regenerar a amostra e o PBIP

Com o projeto fechado no Power BI Desktop, execute na raiz do repositório:

```powershell
python scripts/extrair_aeps.py
python scripts/gerar_projeto_powerbi.py
```

O primeiro comando atualiza o CSV e o JSON. O segundo recria as definições do protótipo com os dados do CSV incorporados ao modelo. Alterações no layout feitas no Desktop devem ser incorporadas ao gerador antes de executá-lo novamente.

