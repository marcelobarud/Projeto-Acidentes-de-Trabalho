# Acidentes de Trabalho — Fase 5.2: Limpeza e otimização

**Estado:** limpeza e geometria simplificada aplicadas; homologação manual do PBIP reportada pelo usuário em 07/12/2026. Encerramento local em consolidação.
**Data:** 07/12/2026
**Base:** `82d50e5b52b8618a16816536cc0db23f75976488`

## 1. Escopo e preservação

O trabalho seguiu o inventário da [Fase 5.1](fase-5-1.md) e a governança de [armazenamento CAT](../../governanca/armazenamento-cat.md). A arquitetura ativa continua com as três páginas, na mesma ordem: `Visão geral`, `UF` e `Metodologia e fontes`. Não houve reconstrução de layout, alteração de filtros, medidas de negócio, relações, pipeline, fontes ou snapshot.

Foi preservada a alteração local preexistente em `powerbi/CAT 2026.SemanticModel/definition/expressions.tmdl`, que contém configuração específica desta máquina. Também foram mantidos os materiais não rastreados do usuário em `docs/design/anatomia-423/` e `docs/design/capturas/fase-4-2-3-pagina.png`. Os dados brutos, os contratos e os snapshots foram preservados; os nove pares de cache autorizados foram removidos, conforme registrado na seção 5.

## 2. Limpeza estrutural

| Recurso | Evidência de dependência | Ação e recuperação |
|---|---|---|
| Cartões ocultos `050ddcc3b7d673988393`, `3c314e0ff31db00d6e47` e `5f62038bfc94bb27eb20` | Busca nos JSON do relatório encontrou cada identificador somente na definição do próprio cartão. Nenhum bookmark ou interação fazia referência a esses visuais. | Definições removidas da página `Visão geral`. Recuperáveis do Git no commit-base. |
| Tabela experimental `Explorar por` | Nenhuma página ativa, bookmark, expressão DAX ou relação de negócio usava o parâmetro. A tabela tinha somente suas três colunas de field parameter. | Removidos TMDL, referência no modelo, nó do diagrama e cinco entradas de metadados culturais exclusivas. O arquivo de cultura continua com o payload JSON válido. A definição anterior continua recuperável no histórico Git. |
| PBIP anterior `Acidentes de Trabalho.pbip` | Sem referência de arquivo a partir do relatório ativo. As referências irmãs do projeto legado continuam resolvendo dentro de seu diretório. | Os 23 arquivos, 59.586 bytes, foram movidos juntos para `powerbi/arquivo-historico/`, preservando as referências relativas. O README agora aponta para `powerbi/CAT 2026.pbip`. O arquivo e os diretórios continuam recuperáveis no arquivo histórico e no Git. |

Os dois artefatos de data automática (`DateTableTemplate_*` e `LocalDateTable_*`), os 13 relacionamentos, os bookmarks vigentes e todos os visuais ocultos ainda vinculados foram preservados. O menu, a anatomia, a página Metodologia e as demais composições também permanecem como estavam.

## 3. Tooltip geográfica e catálogo DAX

O Shape Map da página `UF` agora inclui o nome da região brasileira. Foi adicionada a medida textual de apresentação:

```DAX
Região brasileira = SELECTEDVALUE(DimUFEmpregador[RegiaoBrasileira])
```

Ela usa o contexto da UF em foco. O tooltip existente continua recebendo `% da UF no contexto não geográfico`; sua fórmula mantém o denominador que remove somente os filtros de `DimUFEmpregador`, incluindo registros sem informação geográfica. A contagem, a escala cromática e a dimensão geográfica não foram alteradas. A documentação da Microsoft descreve campos adicionais no espaço de Tooltip e medidas usadas para apresentar valores contextuais ([tooltips visuais](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-visual-tooltips)). A inclusão foi verificada no PBIR e ainda precisa de teste de hover no Desktop.

O [catálogo de medidas](../../arquitetura/catalogo-medidas-cat-2026.md) agora traz uma matriz com finalidade, grupo, dependências entre medidas e vínculo PBIR direto. A comparação dos nomes no TMDL confirma que as 68 medidas existentes foram preservadas sem remoções; `Região brasileira` é a única nova medida, elevando o total estrutural a 69. A matriz não equivale a avaliação no motor DAX; as descrições de execução anteriores no catálogo continuam identificadas como evidência histórica das 47 medidas daquela versão.

## 4. Geometria Shape Map

A geometria simplificada está aplicada ao recurso ativo do Shape Map em `powerbi/CAT 2026.Report/StaticResources/SharedResources/Shapemaps/ibge.br.uf.2025.topo.json`, serializado em 33.365.511 bytes, SHA-256 `c9ce31f300fff9df17380ee2cf000aa7dcdc9988bd239ac5cfca5d38bb76ef76`. A estrutura JSON ativa é idêntica à candidata compacta de 6.464.905 bytes, SHA-256 `c1503276d4f15c71e755e32ef5898efef0c1565ef640a55357b5d6133f02e395`. A referência existente em `report.json` continua apontando para `Shapemaps/ibge.br.uf.2025.topo.json`, com o item `ibge.br.uf.2025.topo`; consulta e objetos de formatação do Shape Map foram preservados.

A geometria IBGE original, 39.945.842 bytes, está preservada em [arquivo de recuperação](../../../powerbi/recuperacao-fase-5-2/ibge.br.uf.2025.topo.original.json), SHA-256 `e7b6f89d511e763809dc3ed5e0692b149ddc546f74105f2b1e69ee6f0241f4e1`, para restauração e uso futuro. A versão candidata continua também em `powerbi/candidatos-fase-5-2/`.

| Verificação | Original preservado | Geometria ativa simplificada |
|---|---:|---:|
| Tamanho serializado | 39.945.842 bytes | 33.365.511 bytes; candidata compacta equivalente: 6.464.905 bytes |
| Vértices | 897.122 | 744.434 (redução de 17,02%) |
| Arquivo | — | redução efetiva de 16,47%; 83,82% corresponde apenas à candidata compacta |
| Formas e códigos UF | 27 | 27; 27 códigos únicos |
| Correspondência com `DimUFEmpregador` | — | 27/27 códigos, nomes e regiões; duas categorias sem código na dimensão permanecem sem forma |
| Arcos | 1.097 | 1.097; referências e transformação preservadas |
| Anéis | 1.034 | 1.034; todos fechados, sem colapso e com orientação preservada |
| Variação máxima de área por UF | — | 0,00000194% |
| Interseções de segmentos | — | 2.140 pares candidatos verificados; nenhuma interseção encontrada |
| Desvio máximo entre caminhos | — | aproximadamente 87 unidades da grade, cerca de 80 m na escala angular do arquivo |

A candidata foi produzida com simplificação Visvalingam–Whyatt usando limiar operacional de 8 unidades de área dupla na grade quantizada, sem instalar ferramentas ou bibliotecas. Objetos, propriedades, códigos, nomes, transformação, arcos compartilhados e extremos dos arcos foram preservados. A dimensão contém 27 códigos IBGE válidos e duas categorias sem código, sem forma atribuída.

A redução de bytes inclui compactação da serialização JSON e não equivale a redução de complexidade de renderização. Não foram medidos tempo de abertura, atualização, renderização ou memória. O Desktop não foi automatizado pelo Codex; em 07/12/2026 o usuário reportou que o PBIP atualizado continua funcionando corretamente. A confirmação não enumera cenários individuais.
## 5. Auditoria de armazenamento e retenção

A auditoria `python scripts/cat/armazenamento.py` foi executada em modo somente leitura antes e depois da exclusão. Antes, confirmou o manifesto de publicação ativa `61cef62d3f714610a0d6f1c2c5a2db96` e os candidatos da cache; depois, a publicação continuou íntegra e os pares removidos não aparecem como candidatos restantes. A configuração local do modelo aponta para `snapshot-v3-e1149bf47c195f5c515ab2fb`, preservado com 150.087.588 bytes; o hash do manifesto é `9b610de5b6d5e1e400e1abf32ff14e7541a4a90a93aa0caf0c97205efb6aac3e`. Os hashes e tamanhos das 12 tabelas declaradas conferem. O snapshot v2 de recuperação, `snapshot-cc577a9d48b9fb090f0d2e7b`, também permaneceu intacto: 80.955.177 bytes, hash de manifesto `1130c02da65ef7163ae537eda34409fc5cd3d72da58717c23b3804f8db02d42d`; as 10 tabelas declaradas conferem.

Valores independentes do snapshot local v3 no período homologado de janeiro a setembro/2026:

| Indicador | Resultado verificado |
|---|---:|
| Registros de CAT | 624.843 |
| Elegíveis à silhueta | 525.062 |
| Fora da silhueta | 99.781 |
| Cobertura anatômica | 84,0% |
| Com UF identificada | 602.404 |
| Sem informação geográfica | 22.439 |
| São Paulo | 210.843 |
| Mãos | 174.698 |

O apontamento local para v3, o snapshot v2, os dados brutos, os contratos e a publicação analítica ativa não foram alterados. O manifesto do snapshot v3 registra `ativado: false` como estado da publicação; nesta estação, o caminho local do modelo ainda aponta explicitamente para esse snapshot, conforme a configuração que já existia.

### Cache local removida após autorização

A auditoria de armazenamento foi executada novamente antes e depois da remoção. Para cada par, o CSV tinha SHA-256 igual ao tratado ativo e o sidecar apresentava checksum, metadados de qualidade e fingerprints válidos. Os caminhos e a soma conferiram com a autorização: 18 arquivos, 636.168.987 bytes lógicos.

As nove chaves correspondem às entradas do manifesto local atual. O pipeline pode consultá-las como atalho opcional durante o processamento; se faltarem, processa as fontes brutas e recria os CSVs e sidecars. A publicação e o modelo ativo usam os tratados/snapshot, não dependem desses arquivos temporários para leitura. Os brutos, contratos, snapshots e publicação permanecem intactos.

| Base dos nomes | Arquivos | Tamanho do par |
|---|---|---:|
| `063a038a838129fc3de28d458f9077ebc883a62bec587fc4851e707ad19ddce6` | `.csv` + `.json` | 41.245.558 bytes |
| `32eedade4c36060f251a7b8f18c205e195e90f488ce1f288e4e3ca1939e88b5e` | `.csv` + `.json` | 50.396.839 bytes |
| `4283e0dafa44d91aee1a8858f74924e7097fda27fa7085a85d3ca4af3486832a` | `.csv` + `.json` | 55.415.930 bytes |
| `4fc63801acddd94ae1499f8bf17ef01a5e37ec8e9e6013744fd7f3ab98a4b47b` | `.csv` + `.json` | 57.886.614 bytes |
| `51f17c9015d54c7d423e3786eebf46bece91f0be53f76984ca0524c6c786db95` | `.csv` + `.json` | 50.435.280 bytes |
| `8336850688fb445c43ea7b4c3e1c35307e746ce66fcef7f6f321b3ea88490e98` | `.csv` + `.json` | 108.178.908 bytes |
| `af9d36bc11280623ed873bb45ec6679d89014670981a36b61fd98f15e4512a84` | `.csv` + `.json` | 164.909.762 bytes |
| `b62b8184fc493b22e2fb982c020fa4d6d11d1bcf789f23193263ea2b18c06d3e` | `.csv` + `.json` | 50.493.705 bytes |
| `c03c09889df8c7f113c5b0c987329d7a2879c74fee577b6d6af02e387fed1371` | `.csv` + `.json` | 57.206.391 bytes |

Foram removidos somente os nove pares acima. A soma lógica dos arquivos foi 636.168.987 bytes; o espaço livre do volume D: aumentou 636.207.104 bytes na medição imediatamente antes e depois. Os outros dois pares CSV/JSON presentes foram mantidos.

A estimativa anterior de 194.580.114 bytes de possíveis duplicidades tratadas não foi aprovada para exclusão: seis publicações históricas carecem de manifesto independente com hashes. Foram mantidas. Entre 27 CSVs tratados, 11 hashes são distintos e 910.186.508 bytes repetidos por igualdade exata; isso não autoriza remover partições sem histórico validado. Nenhum temporário órfão foi encontrado.
## 6. Armazenamento: antes e depois

| Escopo | Antes desta autorização | Estado atual | Interpretação |
|---|---:|---:|---|
| Árvore local sem `.git` | 3.673.173.677 bytes | 3.043.485.901 bytes | −629.687.776 bytes líquidos; inclui a cópia de recuperação e a malha simplificada ativa. |
| `data/` local | 3.601.240.579 bytes | 2.965.071.592 bytes | Redução de 636.168.987 bytes nos 18 arquivos removidos. |
| Espaço livre observado em D: | Medição antes da remoção | +636.207.104 bytes | Leitura do volume imediatamente antes e depois da exclusão. |
| Relatório ativo `CAT 2026.Report` | 40.387.473 bytes | 6.906.536 bytes | −33.480.937 bytes após promover a geometria simplificada. |
| Modelo semântico local | 4.771.625 bytes | 4.771.625 bytes | Sem alteração nesta execução. |
| Geometria original de recuperação | Não havia cópia local separada | 39.945.842 bytes | Cópia com hash validado, fora da definição ativa. |
| Candidato separado | 6.464.905 bytes | 6.464.905 bytes | Mantido como artefato; a mesma geometria está no caminho ativo. |
| Memória e desempenho | Não medidos | Não medidos | Sem alegação de ganho de refresh, renderização ou memória. |

Os tamanhos de arquivo e diretório são lógicos. A variação de espaço livre no volume foi medida separadamente.
## 7. Verificações realizadas

- A auditoria de armazenamento, em modo somente leitura, validou a publicação ativa após a limpeza e não encontrou os nove pares removidos entre candidatos restantes. Os dois pares fora da autorização continuam presentes.
- Os JSON de definição PBIR e a referência do recurso Shape Map foram verificados estruturalmente; o relatório mantém as três páginas e 109 visuais.
- O caminho do recurso continua `Shapemaps/ibge.br.uf.2025.topo.json`; categoria, medida de contagem, gradiente, denominador e os dois campos de tooltip permanecem vinculados.
- A malha ativa é um TopoJSON válido com 27 formas e 27 códigos únicos; código, nome e região correspondem 27/27 à dimensão. As duas categorias sem código da dimensão continuam sem forma.
- A geometria original de recuperação confere com o SHA-256 original; o arquivo ativo confere com o SHA-256 candidato.
- O catálogo DAX contém 69 medidas, incluindo as 68 anteriores e `Região brasileira`.
- `python -m unittest discover -s tests -p test_cat_armazenamento.py -v`: 6 testes, 5 aprovados e 1 ignorado por indisponibilidade de symlink.
- As validações anteriores de publicações, snapshots, indicadores e geometria permanecem documentadas; não foram repetidas auditorias abrangentes nesta continuação.
- `git diff --check` foi executado após a atualização documental e não apontou erros de whitespace; o Git emitiu apenas aviso de normalização de fim de linha em `README.md`.
- Gitleaks 8.30.1: histórico de 31 commits (48,06 MB) e conteúdo staged (51,18 MB) verificados; nenhum vazamento encontrado.

O usuário informou em 07/12/2026 que homologou manualmente o PBIP após a limpeza e a troca da geometria, confirmando que o relatório continua funcionando corretamente. Cenários individuais de hover, bookmarks, filtros e persistência não foram discriminados; não são declarados como testados isoladamente. Gitleaks e commit local são registrados no histórico Git desta entrega; a exportação documental acompanha cada commit.
## 8. Cenários de referência para regressão futura

1. Abrir `powerbi/CAT 2026.pbip`, atualizar usando a configuração local existente e salvar/reabrir.
2. Na página `UF`, testar hover em algumas UFs, incluindo São Paulo e ao menos uma de cada região; conferir região, contagem e percentual. Confirmar que o denominador inclui registros sem UF.
3. Conferir as 27 UFs, nomes, gradiente, ausência de atribuição incorreta e São Paulo (210.843 registros no recorte homologado).
4. Alternar mapa e ranking com e sem filtros selecionados; limpar seleções cruzadas e conferir bookmarks, segmentadores e interações.
5. Conferir navegação, menu, filtros de período e interação anatômica, além da preservação das páginas `Visão geral` e `Metodologia e fontes`.
O usuário já reportou a homologação geral manual desta versão. A lista acima permanece como roteiro de regressão futura; não implica que cada cenário tenha sido confirmado.
## 9. Estado e recuperação

O PBIP atualizado está disponível em [CAT 2026.pbip](../../../powerbi/CAT%202026.pbip). A geometria ativa usa o caminho original já referenciado pelo relatório. A geometria IBGE original está em [recuperação](../../../powerbi/recuperacao-fase-5-2/ibge.br.uf.2025.topo.original.json), preservada também para possível uso futuro na versão Web. O [arquivo candidato](../../../powerbi/candidatos-fase-5-2/ibge.br.uf.2025.topo.simplificado.candidato.json) permanece disponível.

Para reverter a geometria, copiar o arquivo de recuperação para `powerbi/CAT 2026.Report/StaticResources/SharedResources/Shapemaps/ibge.br.uf.2025.topo.json`; a referência do relatório não precisa mudar. As caches são regeneráveis a partir dos arquivos brutos preservados. Os snapshots v2/v3, dados brutos, contratos e publicação não foram alterados. A limpeza estrutural anterior pode ser revertida a partir do commit-base indicado no início; o PBIP anterior permanece arquivado.

A configuração específica da máquina e os materiais não rastreados do usuário permanecem intactos e fora do commit. A limpeza e a geometria foram homologadas manualmente pelo usuário em 07/12/2026. Não houve push, merge ou início da Fase 6.

### Encerramento documental da Fase 5.2

O commit de encerramento foi 5b420df0246908b84e35c00c57b92e42803cc3f0, filho de 82d50e5b52b8618a16816536cc0db23f75976488. Gitleaks 8.30.1 examinou 31 commits (48,06 MB) e o conteúdo staged (51,18 MB), sem encontrar vazamentos.

Após o commit, o exportador produziu sete documentos do HEAD e o manifesto COMMIT.md. Foram conferidos os oito arquivos da pasta com os oito membros do ZIP e a igualdade de seus conteúdos. SHA-256 do manifesto: b8a0031771413addc8f89ae04cfdd64019ce3c86ec447fd4051c3daa8023e630. SHA-256 do ZIP: 0502b024288f7eff17906c1df44bf412ac0b815c1c829477328a8d9290ad7815.
