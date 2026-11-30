# Fase 2.1 — Cobertura histórica da CAT e exportação documental

**Investigação de 29/11/2026.** Os dois catálogos CAT do INSS trazem 83 arquivos de dados e um dicionário, com períodos nominais de janeiro/2011 a setembro/2026. Um glossário está publicado à parte. Foram perfilados dez arquivos com 740.478 registros brutos. A recomendação para a Fase 2.2 é começar pelos lotes de agosto e setembro/2026, pendente de aprovação.

## Evidências e decisões

- A API CKAN permitiu inventariar os lotes e consultar suas datas de cadastro e alteração. Todos os 84 recursos responderam à sondagem parcial. Outubro e novembro/2026 estavam ausentes na consulta, embora o lote de setembro já contenha 199 emissões em 1º de outubro. [Catálogos, lacunas e sobreposições](../../pesquisas/cobertura-historica-cat.md) · [Inventário em JSON](../../dados/inventario-cat.json)
- Novembro/2025 contém 205 linhas emitidas em um dia, todas presentes no lote de outubro. Dezembro/2025 contém 126 linhas emitidas em 1º de dezembro. O objeto de dezembro manteve o SHA-256 da Fase 1. Os catálogos consultados não revelaram lote alternativo ou explicação para a cobertura parcial. [Investigação das anomalias](../../pesquisas/cobertura-historica-cat.md#janelas-recentes-e-anomalia-de-novembrodezembro-de-2025)
- Dois XLSX de jul–dez/2012 têm o mesmo SHA-256. A sobreposição do semestre e do trimestre de 2018 ainda não foi comparada. A transição de maio para junho de 2023 muda o layout e deixa junho sem uma coluna inequívoca de emissão, apesar de ambos os CSVs terem 24 colunas. A contagem no futuro modelo será **Registros de CAT**. Repetição exata de linhas e duplicidade de evento exigem métodos distintos. [Matriz de cobertura, layouts e geografia](../../dados/compatibilidade-historica-cat.md)
- A UF de ocorrência fica bloqueada para filtros e mapas. Os pareamentos sistemáticos atravessam os layouts de 2012 a 2026. UF e município do empregador são candidatos para recortes cadastrais com rótulos próprios, sujeitos à validação de preenchimento e chaves. Não há dimensão residencial validada.

## Volume e arquitetura inicial

| Medida | Base | Resultado |
|---|---|---:|
| Objetos dos dois catálogos | Soma dos tamanhos servidos por HTTP, incluindo dicionário | 2,285 GB |
| Bruto após descontar um duplicado comprovado | Soma anterior menos 55.386.180 bytes de 2012-S2; outras sobreposições permanecem | 2,229 GB |
| Descompactação de mensais observados | Relação CSV/ZIP de cerca de 1,6 a 2,3 nas amostras | 55 a 79 MB para ago–set/2026 como faixa de planejamento; medidos 66,5 MB |
| Ordem de grandeza da série completa | Faixa aproximada de 2.400 a 4.700 linhas por MB bruto, observada nos lotes não anômalos; aplicada a 2.229 MB | 5,3 a 10,5 milhões de linhas brutas, estimativa de capacidade |
| CSV tratado em UTF-8 | Hipótese de 150 a 300 bytes por linha, com dimensões e projeção de colunas | 0,8 a 3,2 GB para a série completa; 22 a 44 MB para as 145.202 linhas do piloto mínimo |

Valores em unidades decimais. A densidade é um cenário de capacidade e varia com formato, compressão, período e layout. O cálculo não mede registros únicos. Para manter brutos, tratados e uma cópia de trabalho, reservar provisoriamente **7 a 12 GB** em uma carga histórica; o pico depende de reter as extrações intermediárias e copiar a versão anterior. A transferência ideal de 2,285 GB levaria cerca de 3 a 13 minutos a 100–25 Mb/s, antes de latência, tentativas, descompactação e escrita. A fase não mediu tempo, CPU ou memória do refresh histórico do Power BI. XLSX requer descompactação e decodificação XML, e múltiplos CSVs podem ser relidos integralmente em um refresh. Processar arquivo a arquivo em Python e emitir CSV UTF-8 continua adequado para o piloto. Para a série completa, medir tempo e pico de memória antes de decidir. Parquet pode reduzir leitura e preservar tipos, e DuckDB pode consultar partições localmente. Ambos exigem validar o caminho de consumo e atualização do Power BI antes de adotar.

## Janelas para a Fase 2.2

| Opção | Lotes nominais e volume bruto | Layout e qualidade conhecidos | Benefícios, riscos e portfólio |
|---|---|---|---|
| **Mínima, recomendada** | Ago–set/2026, 2 ZIPs, 34,3 MB, 145.202 linhas brutas medidas | Mesmo layout posicional de 27 colunas, emissão em todo o mês nominal e no primeiro dia seguinte; CID-10 sem preenchimento útil, UF de ocorrência bloqueada e 191 linhas distintas exatamente iguais entre lotes | Homologa coleta reproduzível, tratamento de borda, anatomia e filtros nacionais em escopo pequeno. Sustenta uma demonstração técnica com cobertura explícita. |
| Intermediária | Jan–set/2026, 9 recursos, 175,9 MB | Jan, ago e set perfilados com 27 colunas; seis lotes ainda sem perfil; jun/2026 é maior (37,9 MB), sem conclusão de qualidade | Testa consistência mensal, estabilidade de rótulos e refresh. Sustenta uma série de portfólio condicionada à validação dos meses restantes. |
| Histórica ampliada | Mai/2023–set/2026, 41 recursos, 550,8 MB | Inclui transição 24/24, layout recente 27, dois lotes parciais em 2025 e layouts intermediários a verificar | Demonstra tratamento de múltiplos layouts e cobertura histórica, com mais risco de comparabilidade. Lotes parciais precisam ser evidenciados no resultado e não usados como totais completos. |

A janela mínima reduz a investigação durante a implementação e já incorpora um caso real de sobreposição entre lotes consecutivos. Para a homologação, manter competência nominal, emissão e ocorrência como eixos independentes, reproduzir a interseção de 191 linhas distintas e preservar a contagem dos registros. O horizonte desejado do dashboard continua sendo a série com cobertura e comparabilidade demonstradas, potencialmente incluindo os blocos de 2011–2023. A seleção do piloto e as correspondências anatômicas pendentes serão decididas pelo responsável do projeto antes da integração ao Power BI.

## Exportação documental e escopo

A política aprovada passa a usar `docs/Ultimos_Documentos/` e `docs/Ultimos_Documentos.zip`. O exportador empacota somente documentos elegíveis do HEAD e o manifesto `COMMIT.md`. A pasta e o ZIP saem da mesma execução sob bloqueio de concorrência, com conferência de conteúdo e tentativa de restauração em falhas na publicação. [Política e procedimento](../../governanca/exportacao-documental.md)

A pasta legada da raiz e o ZIP anterior foram retirados do projeto após comparar seus cinco e nove arquivos, respectivamente, com os originais versionados em `ddd858e` e `481c6d3`. As cópias redundantes foram preservadas temporariamente fora do projeto durante a migração.

A investigação mantém pendentes a causa dos lotes parciais, a igualdade dos lotes de 2018, a semântica geográfica de ocorrência e a homologação dos layouts não amostrados. O escopo da fase foi a investigação, a documentação e o exportador. A carga histórica, a ingestão definitiva e as mudanças no modelo do Power BI ficam para fases posteriores.

## Revisão independente

O reviewer conferiu a suíte, reproduziu as interseções de linhas, verificou os totais dos catálogos e simulou uma falha na troca do ZIP com restauração da pasta e do ZIP anteriores. A revisão detectou que um checkout sem `docs/` impedia exportar um commit sem alterações documentais. O exportador passou a criar a pasta durante a publicação, com cobertura na suíte. A revisão também corrigiu descrições de metadados e a unidade da interseção de linhas. O risco remanescente de uma interrupção abrupta entre as duas renomeações está documentado na política de exportação.
