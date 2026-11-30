# Fase 2.3.2 — Governança analítica e armazenamento da CAT

O usuário aprovou o direcionamento da primeira versão do dashboard para ocorrências de **2026**, com os recursos nominais de janeiro a setembro já homologados. A expansão de 2011–2025 foi adiada. O inventário histórico foi preservado, e Python e CSV seguem na infraestrutura local.

## Composição e qualidade

Os nove ZIPs e a publicação integral foram revalidados localmente. A comparação dos 27 campos e suas multiplicidades confirmou que maio contém integralmente junho (140.513 linhas) e julho (65.528), e que junho contém julho. Comparar a ordem relativa das linhas de emissão de meses posteriores também reproduziu a cadeia. A data de alteração do objeto e o registro no catálogo sustentam a investigação de versões. Os metadados e a documentação encontrados ainda não explicam o critério do INSS para os três lotes.

| Cenário | Registros | Conteúdo e consequência |
|---|---:|---|
| A · tratado integral | 830.893 | Nove recursos, com sobreposições preservadas para auditoria. |
| **B · recomendado** | **624.852** | Sete recursos inteiros. Dispensa junho e julho apenas na composição proposta e conserva, por fingerprint, ao menos a maior multiplicidade encontrada em um recurso. Permanecem 623 excedentes entre recursos e 222 internos. |
| C · precedência diária | 624.142 | Seleciona uma fonte por dia de emissão. Conserva os mesmos dias observados e deixa 87 fingerprints sem representação. |

O cenário B mantém **525.070 registros elegíveis à silhueta (84,03%)**. Abertura proposta no Power BI com janeiro a setembro como recorte padrão e cobertura anual parcial. As nove ocorrências de outubro nos lotes disponíveis ficam identificadas como cauda parcial. A data do acidente é a referência principal e a data de emissão é um eixo administrativo separado. A cobertura populacional por mês continua indeterminada. [Cenários, tipos, regiões e cobertura](../../governanca/composicao-analitica-cat.md) · [Agregados reprodutíveis](../../dados/cenarios-cat-2026.json)

O indicador anatômico principal divide a contagem da região por todos os registros no contexto de filtros. O complementar usa apenas os elegíveis. O clique na forma altera o numerador, preservando o contexto de referência dos dois denominadores. O contrato futuro documenta a qualidade por campo, mantém CID-10 e UF de ocorrência bloqueados e reserva município e UF da sede ao recorte cadastral. Setembro exige aviso separado de cobertura demográfica. A projeção de 17 colunas de B estimou **120,81 MB em CSV**, frente a 430,10 MB dos mesmos lotes em esquema integral. O tamanho e o refresh do modelo seguem por medir. [Contrato de consumo e denominadores](../../arquitetura/contrato-consumo-cat-2026.md)

## Consulta ao INSS

A minuta reúne evidências agregadas, IDs, URLs, datas e hashes, e solicita documentação disponível sobre critérios de publicação, versões, demografia, CID-10 e geografia. Segundo a orientação federal mais recente, o canal de pedidos de acesso à informação é o **Informa.BR**. O contato do Comitê listado no catálogo tem papel complementar. O envio cabe ao usuário. [Minuta pronta](../../pesquisas/consulta-inss-cat-2026.md) · [Serviço oficial](https://www.gov.br/pt-br/servicos/acessar-informacoes-de-orgaos-publicos)

## Armazenamento e retenção

O snapshot local somou **2,51 GB lógicos**. São **175,97 MB** na área bruta, **573,02 MB** na publicação ativa, **1,01 GB** em publicações anteriores e **744,49 MB** em cache. As sete publicações somam 1,58 GB, já incluindo a ativa. O volume D: tinha 397,36 GB livres. O scanner mede tamanhos de arquivos, sem estimar clusters físicos por arquivo.

O dry-run identificou dois diretórios de piloto cujos quatro CSVs são cópias byte a byte das partições ativas de agosto e setembro. A economia estimada e sujeita à aprovação é de **194.580.114 bytes** (194,58 MB). O relatório lista os caminhos exatos. A publicação incremental anterior foi validada para recuperação e permanece protegida com os brutos e a ativa. As demais publicações antigas e o cache permanecem protegidos nesta proposta. A rotina apenas audita e simula. [Inventário, candidatos e retenção](../../governanca/armazenamento-cat.md) · [Alternativas futuras](../../arquitetura/alternativas-armazenamento-cat.md)

## Validação e revisão independente

Os 59 testes de baseline passaram. A suíte final teve 69 casos, com 68 aprovados e um teste de symlink ignorado por privilégio indisponível no Windows. O reviewer também reproduziu a recusa de uma junction NTFS. O Gitleaks conferiu o índice e o histórico.

A revisão reproduziu as inclusões e os cenários por leitura dos ZIPs e outro algoritmo de hash, conferiu os denominadores e confirmou o manifesto da publicação de recuperação. Os achados incluíram a ausência de uma pergunta demográfica explícita na minuta, a possibilidade de substituir o manifesto ativo ao escolher uma saída arbitrária do simulador e verificações de caminhos e arquivos rastreados no armazenamento. Foram ajustados a minuta, a lista restrita de saídas e os controles do dry-run. A execução final reproduziu o JSON da simulação byte a byte e preservou o manifesto ativo.

## Próxima decisão

Aprovar a composição B, o recorte temporal padrão e os denominadores antes da Fase 3. A política de armazenamento e a lista de limpeza exigem autorização própria. A Fase 3 poderá gerar uma publicação analítica separada, importar somente as colunas necessárias e verificar os indicadores em Power BI. A política deve ser reavaliada se o INSS publicar uma versão diferente ou esclarecer o critério de extração.
