# Fase 2.2 — Pipeline piloto de ingestão e tratamento da CAT

A janela de agosto–setembro de 2026 foi aprovada pelo usuário para homologação técnica. O projeto usa **Registros de CAT** como unidade de contagem. A série definitiva dependerá da qualidade e da compatibilidade dos demais lotes.

## Implementação

O pipeline em Python usa o inventário oficial para selecionar recursos mensais. O cache local valida a integridade do ZIP e guarda o conteúdo original por SHA-256. O tratamento verifica a sequência de 27 colunas, interpreta os cabeçalhos repetidos por posição, normaliza datas e marcadores, preserva códigos textuais e aplica a classificação anatômica versionada. Cada linha é rastreável pelo SHA-256 do ZIP e pela posição no membro CSV.

O manifesto só torna uma janela ativa depois de conferir os arquivos tratados e reconciliar as contagens. O cache permite acrescentar competências sem transformar novamente partições válidas. A comparação de linhas mede repetições dentro e entre lotes, preservadas na saída. Um ZIP repetido em dois recursos gera uma partição e liga os dois recursos no manifesto. [Execução local e recuperação](../../arquitetura/pipeline-cat-piloto.md) · [Contrato de dados](../../dados/contrato-cat-piloto.md)

## Homologação com os arquivos oficiais

Os ZIPs já coletados foram incorporados ao cache local após conferência do SHA-256 de cada recurso com o inventário. As duas versões e suas contagens conferem com a Fase 2.1. A primeira publicação incluiu agosto e a segunda reutilizou a partição para acrescentar setembro. A reexecução com a ordem invertida preservou a janela ativa. Reprocessar com as mesmas entradas e regras reproduziu os CSVs byte a byte e o relatório agregado integralmente.

| Competência | Recurso CKAN | Linhas lidas e processadas | Excedentes exatos no lote | Na silhueta |
|---|---|---:|---:|---:|
| Agosto/2026 | `a180debf-6457-4f2d-83ef-4f26d55a4691` | 67.583 | 22 | 56.620 |
| Setembro/2026 | `21f036a2-90e9-42de-bda5-3d43fdb97766` | 77.619 | 97 | 64.710 |
| **Janela** | **2 arquivos brutos distintos** | **145.202** | **119** | **121.330** |

A janela teve **zero registros rejeitados** e **191 linhas distintas iguais entre lotes**. Todas as repetições permaneceram na saída. Entre as classificações, houve 114.288 correspondências inequívocas, 19.694 vínculos apenas no nível amplo, 9.296 registros de partes múltiplas, 1.396 sem localização e 528 de sistemas/aparelhos. Os **121.330 registros visualizáveis** representam **83,56%** da base. A elegibilidade visual é mais estreita que a classificação por região ampla.

Ocorrência e emissão não apresentaram valores ausentes ou inválidos nos campos principais do piloto. Houve **132.387 emissões posteriores à ocorrência**, **34.810 ocorrências fora do mês nominal** e **399 emissões fora do mês nominal**. As duas colunas diárias de ocorrência coincidiram. O motivo, os códigos de CBO e o indicador de óbito ficaram preenchidos no domínio ou formato observado. Permaneceram 19.635 descrições de CBO ausentes, 5.190 códigos de CNAE com marcador `0000`, 37.790 registros sem data diária de nascimento útil para calcular faixa etária e CID-10 sem preenchimento útil nos dois lotes. [Resultados agregados](../../dados/qualidade-cat-piloto.json)

O volume foi de **34,28 MB brutos** e **97,29 MB tratados**. A importação dos ZIPs locais levou 1,24 s. O reprocessamento integral da versão homologada levou **32,97 s**, com pico amostrado de **236,84 MiB** no processo Python. A reexecução reaproveitou a publicação em **2,80 s** e a validação independente pelo terminal levou **1,51 s**. São medições locais desta execução, sem incluir download ou atualização do Power BI.

## Revisão independente

O reviewer encontrou uma dupla contagem na distribuição de ocorrências pelas colunas repetidas, falha no cálculo da faixa etária para nascimento com precisão mensal, dois rótulos truncados de nariz e ouvido que afetavam 833 linhas e tratamento incorreto do marcador CNAE `0000` em 5.190 linhas. A distribuição passou a usar a data de ocorrência da posição 23. A idade requer duas datas com dia. Os dois rótulos foram incluídos como aliases exatos e o CNAE `0000` passou a ser registrado como ausente.

A simulação independente de falha na troca do manifesto preservou a janela anterior byte a byte. Uma reexecução publicou a janela ampliada. Ainda é possível sobrar um artefato sem referência se houver interrupção abrupta. O manifesto anterior continua indicando a janela válida nesses casos.

Os 43 testes automatizados passaram, incluindo arquivos corrompidos, layout incompatível, republicação simulada, reexecução e recuperação de falha. O Gitleaks não encontrou vazamentos no índice ou no histórico inspecionados no encerramento.

## Uso analítico e pendências

Tipo de acidente, CBO, CNAE, natureza da lesão, agente causador, sexo, faixa etária derivada e indicador de óbito estão disponíveis de acordo com o preenchimento e os domínios documentados. A classificação anatômica distingue o vínculo específico, a região ampla, as categorias genéricas e os rótulos ainda pendentes. Cada registro pode contribuir a uma única região da silhueta. Os casos fora da figura continuam na base e fazem parte da contagem de referência.

A UF de ocorrência segue bloqueada. Município e UF da sede do empregador poderão sustentar recortes cadastrais depois de validar as chaves. O CID-10 não tem preenchimento útil no piloto. Não há coluna publicada de lateralidade nem chave oficial de acidente único. Data de nascimento exata e identificador do empregador ficam restritos aos ZIPs originais.

Para a Fase 2.3, avaliar a cobertura anatômica por motivo e competência, validar a regra de denominador com os casos fora da figura e confirmar as categorias que precisam de revisão. Quando a integração for autorizada, testar o conector Pasta com o diretório do manifesto ativo e manter competências, datas de emissão e datas de acidente distintas no modelo. O PBIP existente foi preservado durante a homologação do pipeline.
