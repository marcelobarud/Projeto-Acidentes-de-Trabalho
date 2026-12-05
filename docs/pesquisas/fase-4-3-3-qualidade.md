# Fase 4.3.3 — Reconciliação dos indicadores de qualidade

**Estado:** conferência independente de dados locais; não é validação do visual nem execução de DAX no Desktop.

A agregação em Python leu as linhas da FatoCAT e as dimensões do snapshot v3, usando suas chaves e `data_acidente` entre 01/01/2026 inclusive e 01/10/2026 exclusivo. Cada linha representa um Registro de CAT; nenhuma linha foi deduplicada. O denominador comum é 624.843 registros. A publicação B integral tem 624.852; nove ocorrências em outubro ficam fora da janela.

| Indicador | Correspondentes/elegíveis | Demais registros | Percentual sobre 624.843 |
|---|---:|---:|---:|
| Silhueta | 525.062 | 99.781 fora | 84,0% |
| UF cadastral oficial do empregador | 602.404 | 22.439 ausentes | 96,4% |
| CBO por código de ocupação exato | 623.960 | 877 sem correspondência + 6 marcadores `000000` | 99,9% |
| CNAE por prefixo unívoco de classe | 602.625 | 322 sem correspondência + 21.896 ausentes | 96,4% |

Os totais fecham em cada dimensão, sem chaves órfãs no recorte. Em CBO não há códigos em branco nesse recorte. A relação CNAE é estrutural por prefixo e não prova subclasse ou atividade exercida no evento. Em CBO, a vigência da referência para cada competência CAT e os termos de redistribuição da referência permanecem ressalvas. UF é cadastral do empregador e ausência não é falha de correspondência.

A composição B seleciona recursos inteiros conforme a evidência de inclusão observada e preserva multiplicidades legítimas e sobreposição residual. Sem identificador validado, não é deduplicação definitiva de acidentes ou trabalhadores. Veja [composição analítica](../governanca/composicao-analitica-cat.md), [CBO](fase-4-2-5-cbo.md), [CNAE](fase-4-2-5-cnae.md) e [UF](fase-4-3-2-1-reconciliacao-uf.md).
