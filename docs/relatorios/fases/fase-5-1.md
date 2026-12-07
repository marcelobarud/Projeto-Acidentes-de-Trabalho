# Acidentes de Trabalho — Fase 5.1: Homologação geral e inventário

**Estado:** auditoria estrutural e documental concluída em 07/12/2026. Nenhum arquivo PBIP, modelo semântico, pipeline ou snapshot foi alterado. A homologação visual e interativa no Desktop permanece manual; a Fase 5.2 não foi iniciada.

## 1. Escopo e versão auditada

O `HEAD` auditado é `5bedf7bb6a45bc2758847bb01a6817ec8d1f0d9f`, commit `feat: consolida barra de filtros e segmentadores de periodo`, cujo pai é `5de93ce482d414a276ee0afc247c55c4d6b28791`. A Fase 4.3.4 foi encerrada tecnicamente e a homologação manual dos segmentadores de período e da barra de filtros em `Visão geral` e `UF` foi reportada pelo usuário em 07/12/2026.

A arquitetura atual do PBIP `CAT 2026.pbip` tem três páginas, nesta ordem: `Visão geral`, `UF` e `Metodologia e fontes`. A arquitetura histórica de oito páginas e os projetos anteriores permanecem registros históricos. A auditoria inspecionou a definição salva e a documentação técnica vigente, reaproveitando as reconciliações das Fases 4.2.3, 4.3.2.1, 4.3.3 e 4.3.4. O Desktop não foi automatizado nesta execução.

### Estado Git no início da auditoria

Havia uma alteração local em `powerbi/CAT 2026.SemanticModel/definition/expressions.tmdl`, com a configuração de caminho do snapshot específica desta máquina, e materiais não rastreados em `docs/design/anatomia-423/` e `docs/design/capturas/fase-4-2-3-pagina.png`. Eles foram preservados e excluídos da entrega documental.

## 2. Diagnóstico estrutural e analítico

| Área | Evidência observada | Resultado e limite |
|---|---|---|
| Arquitetura PBIR | `pages.json` enumera `Visão geral`, `UF` e `Metodologia e fontes`; contagens salvas: 36, 34 e 42 visuais. Os 127 JSON da definição analisados abrem sem erro sintático. | Sem falha estrutural de JSON identificada. Isso não valida renderização nem comportamento no Desktop. |
| Dependências visuais | 25 referências de colunas e 44 referências de medidas encontradas nos visuais foram comparadas com o TMDL. Nenhuma referência órfã foi encontrada. | Os bindings salvos apontam para objetos presentes. O resultado não executa as consultas do motor DAX. |
| Modelo semântico | 15 declarações de tabela, 101 colunas, 68 medidas e 13 relacionamentos no TMDL. As pontas dos 13 relacionamentos resolvem para colunas existentes. Há 12 relações do modelo de negócio e uma relação gerada para a tabela automática de datas. | A relação inativa de emissão e a relação ativa por data do acidente estão presentes. Nenhum relacionamento duplicado ou endpoint inválido foi identificado pela inspeção estática. |
| DAX e indicadores | As expressões e contextos analíticos documentados foram comparados às referências das Fases 3 e 4. No recorte de ocorrência jan–set/2026, 624.843 registros; 525.062 elegíveis à silhueta e 99.781 fora, com 84,0% de cobertura. | Não houve execução de DAX no Desktop nesta fase. Os valores abaixo vêm das reconciliações independentes existentes, não de uma nova consulta ao modelo carregado. |
| Navegação e bookmarks | Foram encontrados 8 bookmarks, 14 destinos `PageNavigation` e 13 ligações a bookmarks. Todos os destinos resolvem para uma página ou bookmark presente na definição atual. | A validade das referências é estrutural; clique, preservação de estado e navegação precisam de conferência manual. |
| Período e filtros | `Visão geral` e `UF` usam `DimCalendario[Mes]`, ordenada por `MesNumero`; os filtros de página mantêm `AnoMes` de `2026-01` a `2026-09`. A barra compartilhada e os segmentadores foram homologados manualmente pelo usuário. | A aprovação é reportada pelo usuário e está registrada na Fase 4.3.4. Esta auditoria não repetiu o teste no Desktop. |
| Tooltips anatômica e geográfica | A especificação Deneb contém região anatômica, quantidade e participação no contexto geral; a tooltip omite a participação entre elegíveis, conforme decisão documentada. O Shape Map vincula nome oficial, `Registros de CAT` e `% da UF no contexto não geográfico`. | O campo textual de região brasileira não está vinculado à tooltip do mapa. Renderização, conteúdo em hover e legibilidade permanecem para homologação manual. |
| Correspondência geográfica | A reconciliação independente anterior comparou 27 UFs: 27/27 correspondências, nenhuma UF sem correspondência. No recorte jan–set: 602.404 com UF cadastral oficial do empregador, 22.439 sem localização e SP com 210.843 (33,7434% do total). | A UF descreve o cadastro do empregador, não o local do acidente. Registros sem UF permanecem no denominador nacional. |
| Mapa e ranking | O mapa usa a malha IBGE 2025 registrada no relatório; os estados alternativos de mapa e ranking têm bookmarks próprios. | O binding e os alvos estão presentes. Alternância após seleções cruzadas, filtros residuais e tooltip exigem teste no Desktop. |
| Independência de Metodologia | Os 42 visuais da página editorial não têm bindings de coluna ou medida semântica. Os cartões de informação são fixos para o recorte homologado. | A estrutura não associa os visuais da página a segmentadores analíticos. Não é uma validação de runtime. |

### Reconciliações existentes para homologação

Os valores abaixo são do snapshot v3 e da janela de ocorrência jan–set/2026. Eles fornecem referências para a avaliação manual sem repetir a agregação dos arquivos de dados nesta fase.

| Contexto | Valor esperado |
|---|---:|
| Registros de CAT no recorte | 624.843 |
| Cobertura/elegíveis/não elegíveis à silhueta | 84,0% / 525.062 / 99.781 |
| UF oficial do empregador/sem localização | 602.404 / 22.439 |
| São Paulo | 210.843 (33,7434% do total) |
| CBO por código exato | 623.960; 877 sem correspondência e 6 marcadores `000000`; 99,9% |
| CNAE por prefixo unívoco de classe | 602.625; 322 sem correspondência e 21.896 ausentes; 96,4% |
| Mãos na silhueta, valor anteriormente reconciliado | 174.698; aproximadamente 28,0% do total contextual |

As ressalvas de composição B, registros de CAT, sobreposição e mapeamento de classificações continuam vigentes. Os totais não representam acidentes ou trabalhadores únicos. A CNAE por prefixo não identifica subclasse nem prova atividade no evento; a CBO mantém ressalvas de vigência da referência. As fontes e contas completas estão nos documentos [de qualidade da Fase 4.3.3](../../pesquisas/fase-4-3-3-qualidade.md), [de UF](../../pesquisas/fase-4-3-2-1-reconciliacao-uf.md) e [anatômicos](../../dados/referencia-tooltips-fase-4-2-3.md).

## 3. Validador offline: erros e avisos anteriores

O relatório da Fase 4.3.2.1 registra quatro erros de uma validação offline anterior, associados a dois `$schema` ausentes e ao `fillRule` do Shape Map original, além de avisos de esquema remoto indisponível. A evidência disponível não preserva a saída completa do programa nem permite reproduzir exatamente os quatro apontamentos.

Na definição atual, todos os 127 JSON passam pela leitura sintática e todos incluem `$schema`; portanto, os dois avisos de metadado não se reproduzem no PBIR atual. O Shape Map atual ainda contém a propriedade `fillRule` com configuração `linearGradient2`. Não há base para declarar esse apontamento um falso positivo: é uma diferença de suporte ou uma incompatibilidade que só pode ser resolvida com a versão do Desktop usada pelo usuário. Os avisos de acesso a esquemas remotos descrevem uma limitação de acesso/validação do programa offline e não provam erro de runtime. Resultado: não há erro sintático atual identificado; a aceitação do `fillRule` e a renderização seguem **pendentes de Desktop**.

## 4. Inventário de recursos e dependências

Não foram removidos arquivos nem recursos. A classificação abaixo recomenda próximos passos e não autoriza exclusões.

| Caminho ou identificador | Finalidade e dependências observadas | Classe | Risco e recomendação para avaliação posterior |
|---|---|---|---|
| `powerbi/CAT 2026.pbip` e diretórios `CAT 2026.Report` / `CAT 2026.SemanticModel` | Relatório ativo de três páginas; bindings resolvem para o modelo, e os recursos do mapa e de navegação têm referências ativas. | **Manter** | Remoção ou consolidação quebraria a entrega vigente. Preservar integralmente. |
| `CAT 2026.Report/StaticResources/SharedResources/Shapemaps/ibge.br.uf.2025.topo.json` | Geometria IBGE 2025 de 39.945.842 bytes, registrada no `report.json` e vinculada ao Shape Map da página UF. | **Manter** | Dependência direta de mapa; não é resíduo. Simplificar exige validação cartográfica e novo teste visual. |
| `CAT 2026.Report/StaticResources/RegisteredResources/` — 10 SVGs | Ícones de navegação, filtros, metodologia, UF e ranking; cada arquivo tem referência nominal no PBIR atual. | **Manter** | Não há SVG sem referência detectado. Alterações quebrariam estados ou ícones. |
| Visuais ocultos de menu, mapa/ranking e seus 8 bookmarks | 28 dos 31 visuais ocultos aparecem em estados de bookmark. Os 14 links de página e 13 de bookmark têm destinos existentes. | **Manter** | Remover pode quebrar navegação, alternância ou menu. A interação real ainda requer Desktop. |
| Cartões nativos ocultos `050ddcc3b7d673988393`, `3c314e0ff31db00d6e47` e `5f62038bfc94bb27eb20` na página Visão geral | 3 visuais `card`, não referenciados pelos bookmarks inspecionados; ocupam 14.877 bytes de JSON no total. | **Remover (candidato)** | Baixa economia e risco estruturalmente baixo, mas a finalidade e a possibilidade de restauração precisam de confirmação. Não removidos nesta fase. |
| Tabela `Explorar por` em `tables/Explorar por.tmdl` | Parâmetro de campos com colunas `Explorar por`, `Explorar por Fields` e `Explorar por Order`; nenhum binding detectado nas três páginas ativas. | **Investigar antes de decidir** | Pode ser legado do protótipo ou opção futura. A definição e a cultura ainda a referenciam; a versão Web também pode reaproveitar o conceito. |
| `DateTableTemplate_*`, `LocalDateTable_*` e relação automática em `relationships.tmdl` | Artefatos de data automática; `DimCalendario` também aponta sua hierarquia para `LocalDateTable`, e o modelo mantém time intelligence automático habilitado. | **Investigar antes de decidir** | Desativar ou remover pode alterar hierarquias e recursos gerados pelo Desktop. Não foi observada redundância que justifique remoção nesta fase. |
| 12 relações do modelo de negócio | Relações dimensionais para fato; data de ocorrência ativa e de emissão inativa; endpoints conferidos contra as 101 colunas declaradas. | **Manter** | Nenhuma ponta solta ou relação duplicada foi identificada. A relação de emissão atende um papel temporal distinto. |
| 68 medidas DAX do TMDL atual | Medidas de negócio e apresentação referenciadas por visuais e/ou outras expressões; nenhuma medida sem referência estática foi candidata nesta varredura. | **Manter** | Não foi executada uma análise completa de linhagem no motor DAX. O catálogo documental está defasado quanto à contagem e foi marcado para consolidação. |
| `powerbi/Acidentes de Trabalho.pbip` e seus diretórios `Report` / `SemanticModel` | Prova de conceito anterior, sem ligação de arquivo com o PBIP ativo; conjunto atual ocupa 59.586 bytes. | **Arquivar** | Preservar o registro histórico e não misturar ao relatório ativo. Remover da árvore de trabalho só após aprovação; o histórico Git continuará ocupando espaço. |
| `powerbi/CAT 2026.SemanticModel/.pbi/cache.abf` | Cache local gerado, ignorado pelo Git, com 4.333.828 bytes. Pode ser regenerado a partir do snapshot fixado. | **Remover (candidato)** | Baixo risco após fechar o Desktop; pode aumentar tempo da próxima abertura/atualização. A limpeza não reduz o histórico Git. |
| Snapshots locais em `data/analitica/cat-dimensional/` | O snapshot v3 fixado tem 150.087.588 bytes; o v2 preservado para retorno tem 80.955.177 bytes; há candidatos v3 anteriores de 81,78 MB e outro candidato de 124.940.026 bytes. | **Manter / Investigar** | Manter v3 ativo e v2 de recuperação. A finalidade e os hashes dos outros candidatos devem ser reconciliados antes de qualquer remoção. |
| Publicações tratadas e cache Python em `data/` | 198 arquivos locais somam 3.601.240.579 bytes; `tratados` tem 1.580.495.008 bytes e `temporarios`, 1.059.241.205 bytes. Uma auditoria anterior apontou quatro CSVs idênticos à ativa, 194.580.114 bytes, condicionados à revalidação. | **Investigar antes de decidir** | Este inventário não recalculou hashes nem a elegibilidade do cache. Não usar os 194,58 MB como economia confirmada. Seguir `docs/governanca/armazenamento-cat.md` em revisão futura, com aprovação explícita. |
| Scripts, testes, contratos e relatórios históricos | Sustentam o pipeline, a qualidade, a rastreabilidade, as reconciliações e decisões do projeto. | **Manter** | Nenhum arquivo foi classificado como defasado sem análise de chamadas e finalidade. A futura versão Web reutilizará parte dessa base. |
| `docs/design/anatomia-423/` e `docs/design/capturas/fase-4-2-3-pagina.png` não rastreados | Materiais locais não pertencentes a esta entrega e sem análise de conteúdo nesta fase. | **Manter** | Preservar como trabalho local do usuário e fora do commit atual. |
| `docs/arquitetura/catalogo-medidas-cat-2026.md` | Descreve em detalhe um inventário anterior de 47 medidas; o TMDL atual tem 68. | **Consolidar** | Atualização completa dos metadados das 68 medidas pode ser considerada após revisão deste inventário. A nota de defasagem foi registrada neste encerramento. |

## 5. Linha de base de armazenamento e performance

Bytes lógicos medidos no workspace no início da auditoria em 07/12/2026, antes das edições documentais desta fase; GB/MB abaixo são decimais. Tamanho físico alocado em NTFS não foi medido. O diretório de trabalho inclui arquivos locais ignorados e não rastreados; `.git` é apresentado separadamente. Para arquivos versionados, a soma usa o tamanho dos blobs de `HEAD`, após a normalização de texto definida pelo Git.

| Área | Arquivos | Bytes | Observação |
|---|---:|---:|---|
| Árvore de trabalho, sem `.git` | — | 3.666.605.066 | Inclui dados locais, caches, documentos de exportação e arquivos de trabalho não rastreados. |
| Arquivos rastreados no Git (`HEAD`) | 351 | 49.016.618 | Soma dos blobs versionados; não inclui arquivos locais ignorados nem tamanhos de linha de trabalho. |
| Diretório `.git` | 1.370 | 17.593.918 | Tamanho lógico local; `git count-objects -vH` reporta 7,04 MiB em packs. |
| `data/` local | 198 | 3.601.240.579 | Fora do Git, salvo dois arquivos de exemplo de AEPS que somam 40.378 bytes. |
| Relatório ativo `CAT 2026.Report` | 141 | 40.401.902 | Inclui os 39.945.842 bytes da geometria Shape Map. |
| Modelo semântico local `CAT 2026.SemanticModel` | 26 | 4.781.656 | Inclui 4.333.828 bytes em `cache.abf`; 447.137 bytes dos 23 arquivos do modelo estão rastreados. |
| Projeto anterior `Acidentes de Trabalho` | 23 | 59.586 | Projeto PBIP de prova de conceito; fica fora da arquitetura ativa. |

O modelo declarado tem 15 tabelas TMDL, incluindo dois artefatos de data automática; 101 colunas, 68 medidas e 13 relacionamentos totais. A página ativa tem 112 visuais: 36 em Visão geral, 34 em UF e 42 em Metodologia. Há 31 visuais ocultos, dos quais três cartões não aparecem em estados de bookmark inspecionados.

### Espaço potencialmente recuperável

O candidato mensurável de maior confiança é o cache regenerável `cache.abf` (4.333.828 bytes). Os três cartões ocultos representam mais 14.877 bytes de definições; o projeto anterior ocupa 59.586 bytes na árvore de trabalho. O conjunto desses itens soma **4.408.291 bytes (cerca de 4,41 MB) de espaço lógico na árvore de trabalho**, caso a remoção/arquivamento seja aprovada. A exclusão do projeto antigo ou dos cartões não remove seus objetos do histórico Git. Os 194.580.114 bytes identificados em auditoria anterior de dados não foram revalidados e estão excluídos da estimativa atual. Não se estima economia física nem ganho de performance.

O Shape Map é um recurso ativo e domina o tamanho do relatório. Reduzir sua geometria pode afetar forma, cobertura e legibilidade. O volume de dados e a quantidade de visuais também não bastam para inferir gargalo.

### Performance

Não foram coletados tempos de abertura, atualização, consultas DAX ou renderização nesta fase. O Performance Analyzer anterior teve apenas uma rodada e sem baseline equivalente; a documentação já impede conclusões de ganho/regressão. Os valores antigos de refresh também pertencem a outra execução e não são comparáveis ao estado atual. Nenhum gargalo ou ganho foi afirmado.

## 6. Preservação para a futura versão Web

Manter o pipeline Python, contratos e testes de dados; snapshot v3 ativo e trilha de recuperação aprovada; definições de negócio e DAX; dicionários e classificações oficiais; reconciliações de anatomia, CNAE, CBO e UF; geometrias IBGE e anatômica; recursos do Design System, links de fontes e ressalvas metodológicas. Um parâmetro sem uso no relatório Power BI pode continuar útil à versão Web, então a ausência de binding ativo não basta para excluí-lo. Nenhuma arquitetura nem implementação Web foi iniciada.

## 7. Checklist curto para homologação manual

Registrar separadamente o que foi observado pelo usuário e o que não foi reexecutado nesta auditoria.

1. **Estado limpo e indicadores:** em Visão geral, conferir 624.843 registros, 525.062 elegíveis, 99.781 fora e 84,0%. Selecionar Mãos e conferir 174.698 e tooltip de aproximadamente 28,0%.
2. **Período e barra:** selecionar um mês e depois múltiplos meses em Visão geral e UF; conferir o nome completo em português para um mês, quantidade para múltiplos, preservação da janela jan–set/2026 e distinção entre recorte-base e filtro adicional.
3. **Filtros e menu:** aplicar/limpar combinações dos filtros existentes; expandir/recolher o menu e confirmar que seleções permanecem e a barra acompanha o estado.
4. **UF:** conferir total 624.843, UF oficial 602.404, sem localização 22.439 e SP 210.843 (33,7434% do total). Alternar mapa/ranking antes e depois de seleção; limpar qualquer seleção cruzada residual; conferir mapa, legenda e tooltip.
5. **Anatomia:** conferir seleção e limpeza, vistas anterior/posterior, contagem e participação na tooltip, resposta dos visuais e ausência de dupla contagem por lado.
6. **Metodologia e navegação:** navegar pelas três páginas, conferir independência dos cartões editoriais sob filtros, links oficiais, expansão/recolhimento e os bookmarks de mapa/ranking.
7. **Persistência:** salvar, fechar e reabrir o PBIP; conferir que páginas, filtros e estado padrão continuam válidos.
8. **Performance Analyzer:** em condições registradas, medir refresh e consultas visuais por página; separar primeira execução de repetição com cache, guardar duração por consulta/visual e memória observada. Comparar somente com futura medição usando as mesmas condições.

## 8. Verificações executadas e limites

- Commit da Fase 4.3.4 confirmado no `HEAD`, com pai correto.
- Leitura sintática dos 127 JSON PBIR atuais sem erro; 0 arquivos sem `$schema`.
- Conferência estática de 25 bindings de coluna, 44 de medidas e 13 endpoints de relacionamentos; nenhum destino inválido encontrado.
- Conferência dos 8 bookmarks, 14 destinos de página e 13 links de bookmark; nenhum destino ausente.
- Conferência de referências de recursos: todos os 10 SVGs e a malha Shape Map estão referenciados no PBIR.
- Comparação das reconciliações de valores com a documentação já homologada; nenhuma nova leitura de snapshot foi necessária.
- `python -m unittest discover -s tests -v`: 104 testes; 103 aprovados e 1 ignorado por restrição de symlink no ambiente.
- `git diff --cached --check`: sem problemas de whitespace. `gitleaks protect --staged --source . --redact --no-banner`: nenhum vazamento nos documentos preparados.
- Power BI Desktop não automatizado. Seleção, hover, refresh, persistência e performance seguem dependentes da homologação manual.

## 9. Proposta objetiva para a Fase 5.2

Após o usuário avaliar este inventário, decidir explicitamente quais candidatos manter, arquivar ou remover. A próxima fase pode, conforme aprovação: (1) revisar os três cartões nativos ocultos e o projeto PBIP anterior; (2) revalidar hashes, manifestos, snapshots ativos e cópias de recuperação antes de qualquer retenção de dados; (3) avaliar a tabela `Explorar por` e a configuração de datas automáticas no Desktop; (4) consolidar o catálogo de 68 medidas; (5) homologar o `fillRule`, tooltips e alternância no Desktop; e (6) registrar medidas do Performance Analyzer com condições comparáveis. A Fase 5.2 não está iniciada, e este relatório não autoriza exclusão ou alteração funcional.
