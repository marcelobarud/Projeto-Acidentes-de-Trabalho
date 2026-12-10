# Fase 5.3 — Encerramento definitivo da versão Power BI

**Data:** 07/12/2026
**Estado:** documentação consolidada; versão Power BI encerrada.
**Escopo:** registrar a arquitetura aprovada, os resultados finais, as limitações e a preparação para uma futura versão Web. Não houve mudança visual ou funcional nesta fase.

## 1. Resultado executivo

O PBIP ativo permanece como referência analítica e funcional do projeto: [CAT 2026.pbip](../../../powerbi/CAT%202026.pbip). A versão contém três páginas: Visão geral, UF e Metodologia e fontes.

O usuário informou em 07/12/2026 que homologou manualmente o PBIP após a limpeza e a substituição da geometria do Shape Map, confirmando que o relatório continua funcionando corretamente. Essa aprovação é geral; não enumera separadamente testes de hover, bookmarks, combinações de filtros ou persistência.

A Fase 5.2 foi consolidada no commit local 5b420df0246908b84e35c00c57b92e42803cc3f0, filho de 82d50e5b52b8618a16816536cc0db23f75976488, com a mensagem refactor: remove recursos obsoletos e otimiza armazenamento do power bi. A exportação documental correspondente foi validada. O manifesto da exportação desta fase registra o commit final e sua lista documental.

## 2. Arquitetura definitiva do relatório

| Camada | Estado consolidado |
|---|---|
| Projeto | Power BI em PBIP/PBIR e modelo semântico TMDL; [arquivo ativo](../../../powerbi/CAT%202026.pbip). |
| Páginas | Visão geral, UF, Metodologia e fontes, nesta ordem. |
| Visuais | 33 na Visão geral, 34 em UF e 42 em Metodologia e fontes; 109 no total. |
| Modelo | 14 tabelas, 98 colunas, 69 medidas DAX, 13 relacionamentos e dois artefatos de data automática preservados. |
| Engenharia | Python publica dados planos e dimensionais em CSV; o Power Query lê a versão local fixada; DAX calcula indicadores contextuais; PBIR apresenta e conecta filtros e interações. |

A página analítica ativa é a composição aprovada pelo usuário. As propostas rejeitadas de Anatomia e Visão geral QHD e o plano histórico de oito páginas permanecem apenas no histórico documental e no Git.

### Pipeline e modelo dimensional

O pipeline Python separa os dados brutos preservados, a publicação plana e a publicação dimensional. Os contratos e manifestos verificam identidade de origem, regras, esquema, contagem, hashes e metadados dos arquivos. A publicação dimensional materializa a estrela sem agregar nem deduplicar a fato. O ordinal de origem serve à rastreabilidade de engenharia e não é importado no modelo. Os detalhes estão no [procedimento de atualização](#6-configuração-atualização-e-recuperação), no [contrato dimensional](../../arquitetura/contrato-dimensional-cat-2026.md) e no [modelo dimensional](../../arquitetura/modelo-dimensional-cat-2026.md).

FatoCAT tem grão de uma linha por registro publicado. DimCalendario relaciona-se ativamente pela data de ocorrência; a data de emissão usa relação inativa ativada pela medida correspondente. As demais dimensões filtram a fato em direção única. DimUFEmpregador representa o cadastro do empregador, nunca o local do acidente. O modelo mantém rótulos originais, estados de ausência e códigos especiais.

### Snapshot v3 e Composição Analítica B

O PBIP foi homologado manualmente com o snapshot snapshot-v3-e1149bf47c195f5c515ab2fb. A FatoCAT preserva os 12 campos anteriores e acrescenta a chave de UF do empregador. As dimensões CBO e CNAE incluem atributos de referência e estados de correspondência documentados; a dimensão geográfica contém UF, nome, código IBGE, região e estado de correspondência. Os snapshots v2/v3 e as publicações necessárias à reprodução permanecem locais.

A composição B conserva as repetições residuais dos arquivos de CAT na publicação. Não se deduz que cada linha seja um acidente ou trabalhador único. O snapshot contém 624.852 registros no total; o período analítico homologado de janeiro a setembro de 2026 contém 624.843. Os outros nove registros correspondem a outubro parcial e ficam fora desse período analítico.

### Regras de negócio e denominadores

- Registros de CAT conta linhas de FatoCAT, preservando o grão e as repetições da composição B.
- A data do acidente orienta a análise temporal principal. A data de emissão é distinta e só é ativada pelas medidas específicas.
- O recorte comparável homologado é janeiro–setembro de 2026. Outubro é parcial; comparações mensais fora das regras de completude retornam vazio conforme o catálogo.
- Os denominadores anatômicos retiram DimAnatomia e preservam os filtros não anatômicos. A participação anatômica usa todos os registros de CAT do contexto, inclusive registros fora da silhueta; a participação entre elegíveis usa somente a população elegível.
- A cobertura da silhueta divide registros elegíveis por todos os registros do contexto não anatômico.
- O percentual geográfico remove DimUFEmpregador do denominador e mantém nele registros sem informação geográfica.
- Preenchimento de CNAE/CBO mede disponibilidade de informação, não risco ou taxa por atividade/ocupação. Não foi definida taxa sem exposição compatível.
- Ausências, marcadores e categorias ambíguas não são imputados ou tratados como categorias inexistentes.

O [catálogo DAX](../../arquitetura/catalogo-medidas-cat-2026.md) registra estruturalmente as 69 medidas: 46 de negócio, 21 de interface, uma de validação técnica e uma de apresentação. A contagem é de definições no modelo, não prova execução ou homologação individual de cada medida. O catálogo detalha dependências, filtros, unidades, denominadores e limites.

## 3. Páginas e homologações

| Página | Componentes registrados | Estado de homologação |
|---|---|---|
| Visão geral — 33 visuais | Cartões e indicadores, filtros existentes com menu recolhível, barra HTML de filtros aplicados, visuais analíticos e silhueta anatômica interativa. | A composição manual atual foi aceita pelo usuário. A homologação dos segmentadores de período e da barra foi reportada em 07/12/2026. |
| UF — 34 visuais | Shape Map de 27 UFs do empregador, alternância com ranking, análises por região, sexo e mês, segmentadores e barra de filtros. | Página consolidada e aceita. A homologação dos segmentadores e barra e a homologação geral após a geometria foram reportadas em 07/12/2026. |
| Metodologia e fontes — 42 visuais | Quatro cartões superiores, título e seis etapas HTML independentes, quatro cartões de qualidade e quatro blocos nativos inferiores com botões para fontes oficiais. | Página aprovada no estado salvo, incluindo ajustes manuais do usuário. |

O inventário PBIR detalhado, posições e componentes está no [inventário visual ativo](../../design/fase-4-2-4/inventario-ativo.md). As datas indicam aprovação geral comunicada; não presumem confirmação de cada interação.

## 4. Limitações analíticas conhecidas

- A unidade é registro de CAT, não acidente ou trabalhador único; a composição B mantém sobreposições e repetições observadas.
- O recorte analítico homologado é janeiro–setembro de 2026. Outubro parcial não compõe as comparações apresentadas.
- UF e região descrevem o cadastro do empregador. UF de ocorrência, município, CID-10 e lateralidade não foram integrados.
- As correspondências CBO/CNAE e seus atributos não comprovam vigência histórica nem licença de redistribuição. A CNAE é associada estruturalmente pelo prefixo de classe, conforme documentação.
- Em DAX, a barra de filtros não consegue distinguir de forma confiável se um filtro direto sobre a mesma coluna veio do segmentador ou de uma seleção em gráfico/manequim. Ela apresenta filtros diretos e não trata reduções indiretas de cardinalidade como filtros explícitos.
- A aprovação manual comunicada cobre o estado geral; não enumera cada cenário de tooltip, clique, bookmark, interação cruzada ou persistência.
- Não foram coletadas medições comparáveis de tempo, memória ou renderização antes/depois da limpeza. Portanto, não se declara ganho de performance.

## 5. Limpeza, geometria e armazenamento

A limpeza de armazenamento removeu exclusivamente os nove pares autorizados de CSV/cache, totalizando 636.168.987 bytes lógicos. A medição imediata do espaço livre do volume D: aumentou 636.207.104 bytes. Dois outros pares de cache foram mantidos. Dados brutos, contratos, snapshots v2/v3 e publicações necessárias à reprodução foram preservados. O PBIP anterior segue em powerbi/arquivo-historico/; a geometria original segue em powerbi/recuperacao-fase-5-2/.

**Precisão da geometria ativa:** o recurso referenciado pelo Shape Map tem 33.365.511 bytes no formato JSON salvo, SHA-256 c9ce31f300fff9df17380ee2cf000aa7dcdc9988bd239ac5cfca5d38bb76ef76. Sua estrutura JSON é idêntica à candidata simplificada compacta, de 6.464.905 bytes e SHA-256 c1503276d4f15c71e755e32ef5898efef0c1565ef640a55357b5d6133f02e395: 27 UFs, 1.097 arcos e 744.434 pontos. O tamanho ativo é maior por serialização formatada do JSON. Comparado ao original preservado, de 39.945.842 bytes, a redução efetiva do arquivo ativo salvo é 16,47%; 83,82% descreve somente a candidata compacta, não o recurso ativo. A malha e as referências foram conferidas estruturalmente.

Tamanhos lógicos observados localmente em 07/12/2026:

| Área | Bytes |
|---|---:|
| Pasta do relatório ativo (CAT 2026.Report) | 33.807.012 |
| Modelo semântico ativo (CAT 2026.SemanticModel) | 4.771.625 |
| Arquivo PBIP de entrada | 180 |
| Projeto ativo somado | 38.578.817 |
| Árvore local data/ | 2.965.071.592 |

Esses valores representam tamanho lógico dos arquivos, não espaço de memória ou desempenho do Power BI. A soma de data/ caiu de 3.601.240.579 para 2.965.071.592 bytes após a limpeza autorizada.

## 6. Configuração, atualização e recuperação

1. Preserve os dados e snapshots locais; antes de atualizar, consulte os contratos e o manifesto.
2. Gere ou valide a publicação plana com python scripts/publicar_cat_2026.py e a dimensional com python scripts/publicar_cat_dimensional.py.
3. Feche todas as instâncias do Power BI Desktop e configure o caminho local com python scripts/configurar_powerbi.py. Abra powerbi/CAT 2026.pbip e atualize o modelo.
4. Use python scripts/configurar_powerbi.py --verificar para verificar a seleção local, o parâmetro e o snapshot. Para selecionar uma versão aprovada explicitamente, use python scripts/configurar_powerbi.py --snapshot snapshot-NOME-APROVADO.
5. Não versione o ponteiro local data/analitica/cat-dimensional/caminho-powerbi.local.json nem a expressão absoluta gerada na configuração local em powerbi/CAT 2026.SemanticModel/definition/expressions.tmdl. Preserve o literal local ao fazer alterações em outras definições TMDL.
6. Para recuperar a geometria original, copie powerbi/recuperacao-fase-5-2/ibge.br.uf.2025.topo.original.json para o recurso Shape Map ativo em powerbi/CAT 2026.Report/StaticResources/SharedResources/Shapemaps/ibge.br.uf.2025.topo.json. A referência PBIR não precisa mudar.

A configuração local permanece fora do versionamento; não foi alterada nesta consolidação.

## 7. Recursos preservados para uma futura versão Web

O Power BI é a referência analítica e funcional para uma implementação posterior. Podem ser reaproveitados ou traduzidos, respeitando licenças e proveniência: pipeline Python, contratos e esquemas, manifestos e hashes, snapshots homologados, reconciliações, regras de contagem e denominadores, catálogo DAX, geometria anatômica, malhas geográficas original e simplificada, referências de layout e interações, fontes e metodologia.

A versão Web poderá escolher livremente a experiência visual e tecnológica, mantendo equivalência analítica verificável com as regras e os resultados do Power BI. A Fase 6.0 deverá planejar sua arquitetura; esta documentação não escolhe stack nem inicia implementação.

## 8. Roadmap preliminar e pendências

| Etapa | Direção preliminar | Situação |
|---|---|---|
| Fase 6.0 | Planejamento da arquitetura Web. | Futura; requer planejamento específico e autorização. |
| Fase 6.1 em diante | Desenvolvimento do dashboard Web em incrementos definidos no planejamento. | Futura; não iniciada. |
| Fase 7 | Comparação técnica, analítica e visual entre Power BI e Web. | Futuro; depende da implementação Web. |
| Fase 8 | Material de portfólio e LinkedIn. | Futuro; formato e evidências serão definidos depois. |

Pendências não bloqueantes: resposta metodológica do INSS, avaliação de vigência/licenciamento de atributos CBO/CNAE e confirmação de cenários individuais no Desktop quando houver necessidade de regressão. Não foi executada automação do Desktop. Nenhuma fase posterior foi iniciada.

## 9. Verificações de encerramento

Suíte final: python -m unittest discover -s tests -v executou 104 testes sem falhas; um foi ignorado porque o ambiente não permite criar symlink. A verificação estrutural analisou 126 arquivos JSON do relatório e recursos sem erros, confirmou as três páginas com 33, 34 e 42 visuais, e encontrou correspondência nominal entre as 69 medidas TMDL e as 69 entradas do catálogo DAX. O recurso Shape Map ativo resolve no caminho PBIR esperado e tem estrutura JSON idêntica à candidata compacta; foram confirmadas 27 UFs, 1.097 arcos e 744.434 pontos. O Desktop não foi automatizado.

Gitleaks 8.30.1 examinou o histórico de 32 commits (aproximadamente 99,24 MB) e o conjunto staged; não encontrou vazamentos. Os hashes da exportação documental final constarão no manifesto COMMIT.md gerado para o HEAD. A exportação em docs/Ultimos_Documentos/ e o ZIP correspondente devem conter somente os documentos do HEAD e seu manifesto.
