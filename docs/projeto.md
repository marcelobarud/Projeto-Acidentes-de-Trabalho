# Projeto de análise de acidentes de trabalho

## Objetivo

Analisar a distribuição dos registros de acidente de trabalho por parte do corpo atingida. A primeira versão do dashboard será dedicada a **ocorrências de 2026**, com as competências nominais de janeiro a setembro já homologadas. O painel terá uma silhueta selecionável e detalhamento por período, tipo de acidente, atividade econômica (CNAE), ocupação (CBO), natureza da lesão e agente causador, conforme a qualidade da CAT pública. A UF de ocorrência fica bloqueada até validação. Município e UF do empregador são candidatos a recortes cadastrais próprios.

## Fase 1

A exploração examinou 125.208 linhas da CAT em três competências e validou o protótipo do AEPS 2025 no Power BI Desktop. Os resultados sustentam um piloto de **Registros de CAT**, com controle de layout, datas e cobertura. A disponibilidade de detalhes anatômicos varia por competência e a UF da ocorrência está em investigação.

- [Relatório consolidado e decisões](relatorios/fases/fase-1.md)
- [Auditoria do PBIP e dos scripts](relatorios/fases/auditoria-tecnica.md)
- [Inventário de fontes oficiais](pesquisas/fontes-oficiais.md)
- [Perfil de qualidade da CAT](dados/perfil-cat.md) e [dicionário anatômico preliminar](dados/dicionario-anatomico.md)
- [Proposta de pipeline, modelo dimensional e análises](arquitetura/pipeline-e-modelagem.md)

## Fase 1.1

A governança operacional fica no [AGENTS.md](../AGENTS.md). Os [perfis nativos do Codex](governanca/orquestracao-multiagente.md) e a [exportação por commit](governanca/exportacao-documental.md) têm procedimentos próprios. A Fase 1 continua referenciada pelo commit `481c6d3`. O piloto foi aprovado na Fase 2.2. [Relatório da Fase 1.1](relatorios/fases/fase-1-1.md)

## Fase 2.1

Dois catálogos CAT do INSS publicavam 83 arquivos de dados de jan/2011 a set/2026 na consulta da fase. Dez amostras confirmaram mudanças de layout e lotes parciais em nov–dez/2025. A UF de ocorrência segue bloqueada. A janela técnica recomendada de ago–set/2026 foi aprovada na Fase 2.2. [Relatório da Fase 2.1](relatorios/fases/fase-2-1.md) · [Catálogos e lacunas](pesquisas/cobertura-historica-cat.md) · [Matriz de compatibilidade](dados/compatibilidade-historica-cat.md)

## Fase 2.2

O usuário aprovou ago–set/2026 para homologação técnica. O pipeline produz CSVs por competência, com controle de versões do arquivo original, auditoria de repetições e classificação anatômica conservadora. [Relatório da Fase 2.2](relatorios/fases/fase-2-2.md) · [Execução local](arquitetura/pipeline-cat-piloto.md) · [Contrato](dados/contrato-cat-piloto.md)

## Fase 2.3.1

O usuário aprovou a expansão de janeiro a setembro de 2026. Os nove recursos passaram pelo contrato de 27 colunas. A auditoria encontrou sobreposição expressiva entre maio, junho e julho. As linhas permanecem na publicação técnica e qualquer indicador temporal para o dashboard precisa explicitar a cobertura e a sobreposição. [Relatório da Fase 2.3.1](relatorios/fases/fase-2-3-1.md)

## Fase 2.3.2

O usuário aprovou a homologação da Fase 2.3.1 e definiu 2026 como foco da primeira versão do dashboard. Python e CSV permanecem na infraestrutura local. A composição B, a política de retenção e os denominadores da silhueta seguem como propostas. [Relatório da Fase 2.3.2](relatorios/fases/fase-2-3-2.md) · [Composição analítica](governanca/composicao-analitica-cat.md) · [Contrato de consumo](arquitetura/contrato-consumo-cat-2026.md)

## Fase 4.2.3

Fase encerrada tecnicamente após homologação manual reportada pelo usuário, que fez ajustes diretamente no relatório e confirmou que o resultado atual está correto. O escopo preservou a geometria anatômica original, retirou a aparência tridimensional e manteve uma identidade por grupo anatômico entre vistas, sem inferir lateralidade. O aceite do estado final não detalha individualmente todos os cenários testados. A implementação estrutural, as reconciliações independentes e os testes automatizados do Codex estão distinguidos dos testes visuais e interativos realizados predominantemente pelo usuário no [relatório da Fase 4.2.3](relatorios/fases/fase-4-2-3.md).

## Fase 4.2.4 — Design System e backgrounds

Consolidação documental e recursos reutilizáveis sobre a página Visão geral aprovada, sem alterar PBIP ou modelo. Inclui [inventário ativo](design/fase-4-2-4/inventario-ativo.md), [guia de construção](design/fase-4-2-4/guia-de-paginas.md), tema e background separados e [diagnóstico técnico](design/fase-4-2-4/diagnostico-modelo.md). A aplicação futura de tema/fundo exige teste em cópia e homologação manual; a [fase 4.2.4](relatorios/fases/fase-4-2-4.md) não inicia a etapa 4.2.5.

## Fase 4.2.5 — Pesquisa de fontes e enriquecimento analítico

O planejamento desta etapa previa investigar referências oficiais e fontes complementares, avaliar o enriquecimento de dimensões e a qualidade das informações, documentar cobertura, licenças e limitações, e apresentar possibilidades para aprovação. As decisões e o estado posterior da integração do snapshot v3 estão registrados no checkpoint e no relatório da fase; esta atualização não autoriza novas fontes ou enriquecimentos.

## Roadmap

O [plano diretor visual e de homologação](governanca/plano-diretor-visual.md) registra as fases concluídas e o roteiro da versão Web. A Fase 4.2.3 foi encerrada tecnicamente com a geometria anatômica original. O planejamento da Fase 6.0 está disponível para avaliação em [web/](../web/README.md). A implementação, a comparação e o material de portfólio dependem dos aceites de cada fase.

Na Fase 3.1, o usuário autorizou a adoção provisória do cenário B, o recorte principal de ocorrências jan–set/2026, outubro como cauda parcial e os dois denominadores anatômicos. A consulta ao INSS foi protocolada pelo usuário via Informa.BR e aguarda resposta. O desenvolvimento segue autorizado. A metodologia de sobreposição permanece documentada. No relatório, identificar fonte, cobertura e unidade em registros de CAT. [Fase 3.1](relatorios/fases/fase-3-1.md) · [Diretrizes visuais](../DESIGN.md)

1. Aprovar a composição analítica, a política de cobertura e os denominadores. A decisão de limpeza é independente da escolha de composição. O usuário pode encaminhar a consulta metodológica ao INSS.
2. Na Fase 3, criar a publicação analítica aprovada, implementar o contrato de consumo e validar o Power BI com recorte de 2026. Manter visível que janeiro a setembro são as competências homologadas. Acrescentar outros recursos de 2026 somente após validação e autorização.
3. Tratar 2011–2025 como evolução futura. O inventário e os estudos históricos permanecem disponíveis e a arquitetura conserva os vínculos por layout, versão e competência. [Inventário da CAT](dados/inventario-cat.json) · [Estudo de cobertura histórica](pesquisas/cobertura-historica-cat.md)

## Fontes

| Fonte | Papel no projeto | Acesso |
|---|---|---|
| AEAT e AEPS | Referência para totais previdenciários, séries e comparação por situação de registro. A tabela 31.11 do AEPS 2025 fornece os agregados iniciais do mockup. | [Anuários](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/Dados-estatisticos-previdencia-social-e-inss/anuarios-da-previdencia-social/anuarios-da-previdencia-social) · [Tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019) |
| CAT — INSS | Fonte planejada de microdados para os filtros do painel. A data do acidente e a data da emissão terão campos próprios. | [API do catálogo recente](https://dadosabertos.inss.gov.br/api/3/action/package_show?id=e6219d53-5478-4143-bcb9-a922ee622eca) · [Histórico](https://dadosabertos.inss.gov.br/pt_BR/dataset/inss-comunicacao-de-acidente-de-trabalho-cat) |
| Tabela 13 — eSocial | Referência para o dicionário de partes atingidas. A versão do dicionário e os valores originais precisam ser preservados. | [Tabelas do eSocial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/tabelas.html) |
| SINAN e SIM — Ministério da Saúde | Fontes complementares para notificações em saúde e óbitos. Há sobreposição potencial com a CAT. As contagens devem ser interpretadas por fonte. | [SINAN](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/agravos-de-notificacoes/agravos-de-notificacoes) · [SIM](https://dadosabertos.saude.gov.br/dataset/sim) |
| Benefícios do INSS, RAIS e PNS | Concessões acidentárias, vínculos formais para taxas com cobertura compatível e estimativas amostrais de acidentes autorrelatados. | [Benefícios](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/saude-e-seguranca-do-trabalhador/acidente_trabalho_incapacidade) · [RAIS](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/estatisticas-trabalho/microdados-rais-e-caged) · [PNS](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html?edicao=30563&t=publicacoes) |

## Pipeline e modelo

- **Fase 4.2.1 — tecnicamente concluída no escopo da página única.** `Visão geral` abriu como única página ativa; os indicadores e o filtro de menu foram verificados; após correção de schema, salvamento, reabertura e atualização completa ocorreram sem erro, e os visuais renderizaram. As duas capturas finais foram revisadas e a revisão independente pós-Desktop não apontou bloqueios. A reconciliação fecha 624.852 registros: 624.843 ocorrências de janeiro a setembro mais 9 de outubro parcial; a partição anatômica também fecha (525.062 + 8 elegíveis; 99.781 + 1 não elegíveis). Propostas antigas permanecem no histórico Git e documental. Foco, contraste e estética seguem ressalvas, sem aprovação estética. Páginas analíticas reais e sincronização de filtros entre elas serão implementadas na Fase 4.3, com destinos conectados somente quando as páginas existirem. [Relatório](relatorios/fases/fase-4-2-1.md) · [Plano diretor](governanca/plano-diretor-visual.md)

- **Fase 4.2.2 — encerrada tecnicamente; revisão independente sem bloqueantes e 32 testes aplicáveis aprovados.** Quatro cartões foram verificados no contexto inicial, com `Doença` e em estados de CNAE e ausência de registros documentados; filtros individuais de tipo, período, CNAE e CBO tiveram seleção, limpeza e resposta observadas. O ranking respondeu à seleção `Mãos` (174.698), e período + `Doença` mostrou 2.132. O PBIP principal foi salvo, reaberto e atualizado com o snapshot local válido. O subtítulo de cobertura esclarece que a medida ignora seleção anatômica. A única rodada do Performance Analyzer não permite comparar desempenho por falta de baseline equivalente. Persistem limitações do rótulo `All`, rolagem e cenários não testados; Gitleaks não encontrou vazamentos no conteúdo preparado. Não houve aprovação estética. Capturas: [página](design/capturas/fase-4-2-2-pagina.png), [filtros](design/capturas/fase-4-2-2-filtro.png), [detalhes](design/capturas/fase-4-2-2-detalhes.png) e [cartões](design/capturas/fase-4-2-2-cartoes.png). [Relatório](relatorios/fases/fase-4-2-2.md) · [Componentes HTML](design/componentes-html.md)

- **Fase 4.1.1 — proposta consolidada para avaliação.** O usuário definiu estilo B com distribuição inspirada em C. O menu é estático; expansão, navegação, tooltips, seleção, bookmarks e contexto de filtros foram transferidos à Fase 4.2. [Relatório](relatorios/fases/fase-4-1-1.md) · [Fundo experimental](design/consolidacao/background.md) · [Iconografia](design/consolidacao/iconografia.md)

- **Fase 4.1 — propostas experimentais preservadas no histórico.** Foram criadas três páginas comparáveis com o mesmo modelo, menus e anatomia conceituais; elas não descrevem a estrutura atual do relatório consolidado. As propostas e capturas permanecem no histórico Git e na documentação. Nenhuma identidade foi aprovada definitivamente. [Relatório](relatorios/fases/fase-4-1.md) · [Comparação e capturas](design/propostas-identidade-visual.md)

- **Fase 3.2.1 homologada tecnicamente nos contextos documentados.** O parâmetro vazio foi corrigido localmente; o PBIP principal foi salvo, reaberto e atualizado, com reconciliação DAX. As interações entre visuais seguem para a Fase 4.2. [Relatório complementar](relatorios/fases/fase-3-2-1.md) · [Configuração e atualização](arquitetura/modelo-dimensional-cat-2026.md#atualizar-em-outro-computador)

- **Fase 3.2.** As medidas e seus contextos estão no [catálogo DAX](arquitetura/catalogo-medidas-cat-2026.md). O [relatório original](relatorios/fases/fase-3-2.md) registra a situação ao fim da fase; a homologação técnica foi complementada na Fase 3.2.1, mantendo as interações visuais para a Fase 4.2.

- **Diretriz de desempenho integrada.** A engenharia Python entrega fato, dimensões, chaves e validações. O Power Query importa o snapshot e aplica esquema e tipos, com o calendário como exceção gerada no Power BI. O modelo semântico administra estrutura e propagação. DAX calcula medidas dependentes do contexto. Compare tempo, memória e armazenamento de ponta a ponta a cada otimização. [Contrato dimensional](arquitetura/contrato-dimensional-cat-2026.md) · [Fase 3.1.1](relatorios/fases/fase-3-1-1.md)

- **Protótipo atual.** O extrator Python lê a tabela anual do AEPS, valida as somas e gera CSV e JSON. Cada linha descreve uma parte atingida e um motivo, com uma contagem agregada. O CSV carrega somente casos com CAT registrada. O AEPS 2025 contabiliza 829.297 nessa condição e 108.691 sem CAT, com parte do corpo ignorada. O gerador do PBIP incorpora o CSV ao modelo local e o visual Deneb usa a geometria de `powerbi/silhueta.json`.
- **Extração mensal.** O piloto aprovado para ago–set/2026 preserva originais e tratados fora do Git, com manifesto por janela e versão por SHA-256. O CSV UTF-8 mantém um esquema estável no layout piloto. [Execução local](arquitetura/pipeline-cat-piloto.md) · [Contrato](dados/contrato-cat-piloto.md)
- **Modelo de microdados planejado.** Usar uma tabela de registros da CAT e dimensões de data, parte do corpo, atividade econômica e ocupação. Usar a data do acidente como referência temporal inicial. O conector Pasta pode combinar os CSVs mensais.
- **Contagem.** Usar “Registros de CAT” no painel de microdados até verificar quais identificadores permitem tratar reaberturas, retificações e comunicações de óbito. A amostra do mockup usa a contagem oficial agregada “Com CAT registrada”.

## Regras para a silhueta

- A cor representa quantidade e muda conforme o motivo selecionado. As duas figuras mostram as vistas frontal e posterior quando necessário e os lados pintados compartilham a mesma contagem.
- Classificar cada categoria de origem em uma única região. Categorias múltiplas de uma região identificável podem ficar nessa região. A categoria genérica “Partes Múltiplas” fica fora da figura, assim como sistemas e aparelhos e registros sem localização da lesão.
- O percentual usa o total nacional com CAT registrada para o motivo selecionado, incluindo as categorias fora da figura. A seleção de uma região mantém esse denominador.
- O filtro por motivo recalcula os indicadores e a escala de cor. Clicar na silhueta destaca a região e filtra a tabela de detalhes, com os indicadores no contexto do motivo selecionado.
- Validar disponibilidade e preenchimento da lateralidade antes de exibir contagens distintas por lado. Para cada competência de microdados, revisar categorias sem correspondência antes de atualizar o modelo.

## Registro de decisões

| Data | Decisão | Estado |
|---|---|---|
| 2026-11-29 | Adotar Python e CSV para preparação dos dados e Power BI para o painel. | Aprovada |
| 2026-11-29 | Prototipar com agregados nacionais preliminares do AEPS 2025 e filtro por motivo. | Implementada no PBIP |
| 2026-11-29 | Usar um agrupamento anatômico inicial e manter a categoria publicada no detalhamento. | Em revisão com o mockup |
| 2026-11-29 | Conferir amostras mensais da CAT. A comparação observou dois layouts, nenhuma chave explícita de evento ou trabalhador, ausência de lateralidade e anomalia geográfica. | Validada para a amostra. Geografia em investigação |
| 2026-11-29 | Substituir o mockup web pelo PBIP, com seleção anatômica em Deneb e detalhamento nativo. | Implementada no PBIP |
| 2026-11-29 | Manter “Registros de CAT” como unidade para microdados e AEAT/AEPS como referência por edição e universo. | Validada para as amostras |
| 2026-11-29 | Definir o piloto mensal e aprovar as correspondências anatômicas antes de integrar novos dados ao PBIP. | Janela aprovada na Fase 2.2. Revisão das correspondências pendente para o painel |
| 2026-11-29 | Exportar os documentos do HEAD após cada commit autorizado em pasta e ZIP espelhados em `docs/`, com manifesto e caminhos relativos. | Implementada na Fase 2.1 |
| 2026-11-29 | Configurar quatro executores Luna High e um reviewer acionado diretamente pelo orquestrador, com herança de modelo e effort. | Implementada · [evidências](relatorios/fases/fase-1-1.md#homologação-no-codex) |
| 2026-11-29 | Bloquear recortes por UF da ocorrência até validação da semântica e da codificação. Avaliar município e UF do empregador com o rótulo cadastral. | Fundamentada nas amostras |
| 2026-11-29 | Usar ago–set/2026 como piloto técnico, mantendo em aberto o horizonte histórico do dashboard. | Recomendada na Fase 2.1 e aprovada na Fase 2.2 |
| 2026-11-29 | Aprovar os lotes de agosto e setembro/2026 para homologar a ingestão e o tratamento da CAT. | Aprovada pelo usuário na Fase 2.2 |
| 2026-11-29 | Atualizar o objetivo do painel para bloquear a UF de ocorrência e explicitar o caráter cadastral dos recortes do empregador. | Registrada na Fase 2.2 |
| 2026-11-30 | Expandir a publicação técnica da CAT para jan–set/2026 e manter as regras de contagem da Fase 2.2. | Aprovada pelo usuário na Fase 2.3.1 |
| 2026-11-30 | Dedicar a primeira versão do dashboard a ocorrências de 2026, preservar os estudos de 2011–2025 e operar com Python/CSV na infraestrutura existente. | Aprovada pelo usuário na Fase 2.3.2 |
| 2026-11-30 | Adotar composição B para a camada analítica e dois denominadores para a silhueta. | Aprovada em caráter provisório na Fase 3.1. A política de exclusão local segue pendente |
| 2026-11-30 | Materializar a estrela no Python e fixar o snapshot dimensional no Power BI. Usar chave inteira estável apenas na dimensão anatômica, onde a redução do CSV foi medida. | Diretriz aprovada e implementada na Fase 3.1.1 |
| 2026-12-01 | Criar três direções visuais experimentais comparáveis em páginas do mesmo relatório e preservar a escolha e eventual combinação para o usuário. | Implementada para avaliação na Fase 4.1; páginas preservadas no histórico Git/documental, identidade definitiva pendente |

Registre novas decisões na tabela com data, impacto e estado. Atualize as regras e os links nas seções correspondentes quando houver mudanças.

O tema-base CY24SU10 veio do pacote de exemplo do [Microsoft Fabric CLI](https://github.com/microsoft/fabric-cli/tree/main/src/fabric_cli/commands/fs/payloads/Blank.Report). A licença acompanha o recurso no repositório.


### Checkpoint da Fase 4.2.5

Pesquisa de fontes e testes exploratórios registrados em [fase-4-2-5.md](relatorios/fases/fase-4-2-5.md). A integração permanece condicionada à decisão do usuário; a fase não está integralmente concluída.


### Candidato dimensional — checkpoint 4.2.5

O [candidato isolado](pesquisas/fase-4-2-5-candidato.md) foi preparado sem promoção e sem alteração do Power BI; integração definitiva e encerramento dependem da decisão do usuário. Ver [relatório](relatorios/fases/fase-4-2-5.md).


### Fase 4.2.5 — integração v3 homologada manualmente

O usuário confirmou a homologação manual do PBIP principal com snapshot v3, filtros funcionais e ausência de perda de funcionalidades anteriores. Essa aprovação geral não comprova individualmente cada interação. O retorno v2 é estruturalmente compatível pelos ramos de esquema v2 no Power Query; atualização de rollback requer confirmação isolada. O snapshot v2 anterior e o ponteiro permanecem preservados. A localização representa o empregador; município, CID e UF da ocorrência não foram integrados. Ver [relatório](relatorios/fases/fase-4-2-5.md), [arquitetura](arquitetura/modelo-dimensional-cat-2026.md) e [referências oficiais](pesquisas/fase-4-2-5-referencias.md).


## Fase 4.3.0 — arquitetura analítica

Planejamento histórico de oito páginas aprovado à época, agora suspenso para revisão da arquitetura: [plano](arquitetura/fase-4-3-0-plano.md) e [relatório](relatorios/fases/fase-4-3-0.md). A página Anatomia foi implementada como experimento e removida após não aprovação; não iniciar as demais páginas sem novo direcionamento.

## Fase 4.3.1 — Anatomia

A proposta experimental não foi aprovada e sua página foi retirada do relatório durante a consolidação manual. O relatório e a [reconciliação independente](pesquisas/fase-4-3-1-reconciliacao.md) preservam o histórico e os resultados técnicos, sem homologação da proposta.

## Fase 4.3.1.1 — Visão geral QHD experimental

A proposta QHD foi rejeitada e retirada do relatório ativo. O usuário reconstruiu manualmente a página principal e ela foi consolidada como única `Visão geral`; ver registro atualizado abaixo e [relatório](relatorios/fases/fase-4-3-1-1.md).

## Fase 4.3.2.1 — Página UF e Shape Map

A página UF foi preparada com 29 visuais, incluindo Shape Map e gráficos por região do empregador, sexo e mês de ocorrência; não há tabela de conferência no estado salvo. O gráfico que usa `DimSexo[sexo_original]` foi corrigido estruturalmente para o título `Registros de CAT por sexo`. O usuário autorizou o commit da entrega, sem que isso seja tratado como aprovação estética ou homologação individual das interações. O mapa salvo usa `brazil.states.topo`, apresenta `[Registros de CAT]` em saturação e não tem tooltip analítica. A fonte contém 31 formas (27 UFs e quatro áreas litigiosas); 11 nomes não têm correspondência textual exata por diacríticos, e normalização interna pelo Desktop não foi comprovada. O TopoJSON IBGE preparado não é a fonte referenciada pelo visual. A avaliação de renderização, cobertura, filtros, seleções, tooltips e navegação no Desktop permanece distinta das verificações técnicas. Ver [relatório da Fase 4.3.2.1](relatorios/fases/fase-4-3-2-1.md), [reconciliação independente por UF](pesquisas/fase-4-3-2-1-reconciliacao-uf.md) e [pesquisa cartográfica](pesquisas/fase-4-3-2-1-cartografia.md).

## Estado atual do relatório — 07/12/2026

O usuário considera aceitáveis visualmente as páginas `Visão geral`, `UF` e `Metodologia e fontes`; esta última foi aprovada no estado salvo após os ajustes finais e alterações manuais do usuário. A página UF foi consolidada com Shape Map, paleta Laranja Industrial e alternância proposta com ranking. Em 07/12/2026, o usuário reportou a homologação manual dos segmentadores de período e da barra de filtros aplicados em `Visão geral` e `UF`. A composição analítica manual, geometria anatômica, modelo dimensional e snapshot v3 foram preservados. A aprovação geral não enumera testes de interação individuais. Anatomia e QHD permanecem rejeitadas e fora do relatório ativo. A composição visual é conduzida pelo usuário, com apoio técnico do Codex. Ver [Design](../DESIGN.md), [inventário vigente](design/fase-4-2-4/inventario-ativo.md) e [plano diretor](governanca/plano-diretor-visual.md).


## Arquitetura vigente — decisões de 04, 05 e 07/12/2026

O relatório consolidado contém três páginas, nesta ordem: `Visão geral`, `UF` e `Metodologia e fontes`. A arquitetura histórica de oito páginas da Fase 4.3.0 permanece apenas como registro histórico. As Fases 5.1, 5.2 e 5.3 estão documentadas; a Fase 5.2 foi homologada manualmente e o encerramento documental do Power BI ocorre na Fase 5.3. O planejamento Web preliminar não define tecnologia nem inicia a Fase 6.

## Fase 4.3.3 — Metodologia e fontes

Terceira página editorial aprovada pelo usuário no estado atualmente salvo. O conteúdo traz dados fixos do snapshot homologado, metodologia, limitações, glossário e fontes oficiais. Os cartões superiores e de qualidade preservam as medidas informativas; as etapas são visuais HTML separados e os quatro blocos inferiores são nativos do Power BI. Indicadores e critérios estão na [reconciliação](pesquisas/fase-4-3-3-qualidade.md); o [relatório](relatorios/fases/fase-4-3-3.md) registra a implementação, as verificações estruturais e os limites da homologação. Esta entrega não inicia a Fase 5.

## Fase 4.3.4 — Segmentadores de período e barra de filtros aplicados

Encerramento funcional após homologação manual reportada pelo usuário em 07/12/2026. Os segmentadores das páginas `Visão geral` e `UF` usam `DimCalendario[Mes]`, com nomes completos em português e ordenação por `DimCalendario[MesNumero]`. Os filtros de página `DimCalendario[AnoMes]` continuam limitados a janeiro–setembro de 2026; a barra compartilhada mostra o nome completo para um mês e a quantidade para múltiplos meses. Medidas de negócio, relacionamentos de data e filtros das demais dimensões foram preservados. Ver [relatório da Fase 4.3.4](relatorios/fases/fase-4-3-4.md), [inventário vigente](design/fase-4-2-4/inventario-ativo.md) e [plano diretor](governanca/plano-diretor-visual.md).

## Fase 5.1 — Homologação geral e inventário

Auditoria estrutural e documental do relatório ativo, sem alterações no PBIP, modelo, pipeline ou snapshot. A definição contém três páginas, 112 visuais e referências estruturais sem destinos inválidos. O inventário classifica candidatos, dependências, riscos e uma linha de base de armazenamento; a verificação visual, de runtime e performance continua no checklist manual. A Fase 5.2 não foi iniciada. Consulte o [relatório da Fase 5.1](relatorios/fases/fase-5-1.md).

## Fase 5.2 — Limpeza e otimização

As alterações estruturais autorizadas estão aplicadas: três cartões sem dependências foram removidos, `Explorar por` foi retirado e o PBIP anterior está arquivado. O tooltip recebeu `Região brasileira`; as 68 medidas anteriores, os relacionamentos e os artefatos de data automática foram preservados. O catálogo atual registra 69 medidas.

Foram excluídos exclusivamente os nove pares de cache autorizados (18 arquivos, 636.168.987 bytes lógicos). A medição imediata do volume D: registrou 636.207.104 bytes livres adicionais. Os demais pares, snapshots v2/v3, dados brutos, contratos e publicações foram preservados.

A geometria simplificada está aplicada ao Shape Map e a original está preservada em `powerbi/recuperacao-fase-5-2/`. O usuário reportou em 07/12/2026 que homologou manualmente o PBIP e confirmou seu funcionamento. A estrutura do recurso ativo é igual à candidata; os tamanhos serializados e os resultados estão esclarecidos no [relatório da Fase 5.2](relatorios/fases/fase-5-2.md). Não houve push, merge nem início da Fase 6.

## Fase 5.3 — Encerramento definitivo da versão Power BI

A documentação final registra a arquitetura ativa de três páginas, o pipeline e o modelo dimensional, o snapshot v3 com Composição B, as regras e denominadores, o inventário estrutural de 69 medidas, as homologações manuais comunicadas, as limitações e os resultados efetivos da limpeza. O Power BI passa a ser a referência analítica e funcional para uma possível implementação Web, que terá liberdade visual e tecnológica e deverá manter equivalência analítica. Consulte o [relatório da Fase 5.3](relatorios/fases/fase-5-3.md).

Na Fase 5.3, a equipe registrou o roteiro preliminar para planejamento, desenvolvimento Web, comparação e materiais de portfólio.

## Fase 6.0 — Planejamento da versão Web

| Data | Decisão | Estado e impacto |
|---|---|---|
| 07/12/2026 | Desenvolver a versão Web local em `web/`, compartilhando os CSVs do snapshot v3 e a identidade cromática do Power BI. | Aprovada no briefing. O Power BI homologado em `a2c9f9c3ae12e1b82ee1e5437060a88a7e3f66e7` é o baseline de equivalência. |
| 07/12/2026 | Usar frontend React/TypeScript com gráficos ECharts e SVG, e consultas agregadas locais DuckDB por FastAPI. | Recomendação para aprovação. Consumo de memória e latência serão avaliados na Fase 6.1. [Arquitetura](../web/arquitetura.md) |
| 07/12/2026 | Dividir a implementação em fundação e recorte funcional (6.1) e dashboard integrado com homologação (6.2), seguidos pelo estudo (7) e portfólio (8). | Proposta para aprovação por fase. [Roadmap](../web/README.md) |

[Relatório da Fase 6.0](relatorios/fases/fase-6-0.md) · [Documentação inicial Web](../web/README.md)

## Fase 6.1 — Fundação Web e primeiro recorte funcional

A arquitetura proposta foi aprovada no briefing da fase. O primeiro fluxo Web consulta a publicação v3 homologada e oferece filtros de período, tipo, CNAE e CBO, quatro indicadores e seleção cruzada entre silhueta e ranking CNAE. A implementação está disponível para avaliação manual. O commit da fase depende do aceite do usuário. [Relatório](relatorios/fases/fase-6-1.md) · [Execução local](../web/README.md)

## Fase 6.2.1 — Exploração criativa da interface Web

Em 08/12/2026, a avaliação do usuário considerou a base técnica promissora e a composição da Fase 6.1 insuficiente como direção visual definitiva. O laboratório em `/lab/` disponibiliza três propostas isoladas para avaliação. A escolha ou combinação de propostas antecede a implementação definitiva. [Relatório e referências](relatorios/fases/fase-6-2-1.md)

## Fase 6.2.2 — Proposta integrada B+C

Em 08/12/2026, o usuário autorizou a proposta integrada inspirada no mockup Laboratório CAT. A rota experimental `/premium/` organizou as quatro páginas, com seis módulos consultando a publicação homologada. [Relatório](relatorios/fases/fase-6-2-2.md)

## Fase 6.2.3 — Complementação metodológica e consolidação Web

A direção visual premium e os refinamentos foram aprovados no briefing. A interface CAT 2026 ocupa a rota principal. A Metodologia documenta a Composição B, o fluxo efetivo de dados, os indicadores de qualidade e o uso do mesmo snapshot v3 pelas duas implementações. O estado anterior fica recuperável na branch local `codex/checkpoint-web-6-2-2`. Em 08/12/2026, o usuário reportou aprovação manual da consolidação, incluindo os refinamentos e a Metodologia ampliada, e autorizou seu encerramento local. [Relatório](relatorios/fases/fase-6-2-3.md)

## Fase 6.3 — Homologação Web

A entrega técnica comparou os agregados em uso com as reconciliações do Power BI, conferiu as quatro páginas no Edge e registrou desempenho local, dependências e as correções de acessibilidade. Em 08/12/2026, o usuário reportou o aceite manual da versão Web definitiva e autorizou o encerramento local da fase. [Inventário e evidências](relatorios/fases/fase-6-3.md)

## Fase 6.4 — Conhecimento técnico e visual reutilizável

Em 08/12/2026, a destilação da versão Web homologada reuniu o acervo de referências visuais do CAT 2026, mantido separadamente do repositório. O acervo documenta como a exploração de referências, as propostas iniciais e o mockup aprovado orientaram o design do painel. Os guias e exemplos registram layouts, componentes, visualizações, interações, arquitetura e metodologia de criação. [Inventário, origens e instruções](relatorios/fases/fase-6-4.md)

## Fase 7.1 — Preparação do estudo comparativo

O usuário aprovou o protocolo em 08/12/2026 com dez aberturas por aplicação e dez amostras válidas iniciais por ação principal. O protocolo fixa os commits, os critérios objetivos de ampliação simétrica e o roteiro manual. [Protocolo Power BI × Web](relatorios/fases/fase-7-1.md)

## Fase 8 — Preparação local do portfólio

Em 10/12/2026, definiu-se que a comparação de portfólio destaca design, navegação, filtros e interação. A coleta formal de desempenho fica fora desta etapa. As evidências da Fase 7.2 ficam preservadas para consulta técnica. A vitrine e as instruções de execução local das duas versões estão prontas para revisão. [Vitrine](../README.md) · [Escopo e origem das capturas](relatorios/fases/fase-8.md)
