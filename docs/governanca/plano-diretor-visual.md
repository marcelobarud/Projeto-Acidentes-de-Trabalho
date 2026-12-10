# Plano Diretor de Desenvolvimento Visual e Homologação
## Projeto Acidentes de Trabalho — CAT Brasil

## 1. Finalidade

Este documento estabelece a sequência de desenvolvimento das próximas etapas do dashboard de Acidentes de Trabalho, orientando a implementação, homologação e evolução dos componentes visuais e analíticos.

O planejamento busca assegurar:

- Qualidade visual.
- Consistência da interface.
- Confiabilidade analítica.
- Reutilização de componentes.
- Interatividade.
- Performance.
- Manutenibilidade.
- Governança documental.
- Aprovação humana das decisões relevantes.

O plano não representa autorização automática para executar todas as fases.

Cada etapa deverá ser iniciada mediante direcionamento do usuário e encerrada com evidências suficientes para avaliação.

## 2. Estado inicial

A infraestrutura de dados, o modelo dimensional e a camada de medidas DAX foram homologados nas fases anteriores.

A Fase 4.1.1 encerrou tecnicamente a experimentação das identidades visuais e apresentou uma página consolidada.

Commit de referência:

`8248472adb5202661b19ba11b65561455b717d22`

A direção visual escolhida combina:

- Identidade cromática e estilo da proposta B.
- Distribuição de visuais inspirada na proposta C.
- Aparência de aplicação web moderna.
- Navegação lateral compacta e expansível.
- Iconografia vetorial consistente.
- Backgrounds reutilizáveis.
- Representação anatômica original, preservada como base funcional; aparência tridimensional retirada do escopo da Fase 4.2.3.

A direção geral está estabelecida, mas o acabamento definitivo dos componentes permanece em desenvolvimento.

As propostas anteriores deverão ser preservadas como histórico até decisão posterior do usuário.

## 3. Princípios de desenvolvimento

### 3.1. Identidade visual

O dashboard deverá apresentar aparência próxima à de uma aplicação web moderna, evitando limitar sua qualidade estética à formatação convencional de visuais do Power BI.

As referências externas fornecidas pelo usuário continuarão orientando a qualidade da interface, sem reprodução literal de seus layouts.

### 3.2. Desenvolvimento orientado a componentes

Os componentes deverão ser desenvolvidos e homologados individualmente antes de sua utilização em todas as páginas.

Priorizar:

- Reutilização.
- Consistência.
- Padronização.
- Separação entre apresentação e regras de negócio.
- Facilidade de manutenção.
- Documentação.

### 3.3. Escolhas tecnológicas

Avaliar, conforme a necessidade:

- HTML Content.
- Deneb.
- SVG.
- Visuais nativos.
- Botões.
- Bookmarks.
- Temas JSON.
- Backgrounds vetoriais e rasterizados.

A escolha deverá considerar qualidade visual, funcionalidade, performance, licenciamento e compatibilidade.

Não estabelecer uma obrigação artificial de utilizar determinada tecnologia em todos os componentes.

Não introduzir dependências pagas sem aprovação.

### 3.4. Preservação da arquitetura analítica

Preservar o modelo dimensional, a composição analítica B, o pipeline Python, a publicação dimensional e as regras de negócio homologadas.

A unidade analítica permanece sendo registros de CAT.

Não interpretar registros como acidentes ou trabalhadores únicos.

Não ampliar a cobertura histórica ou modificar a composição da base sem autorização específica.

### 3.5. Dimensões

Manter inicialmente o canvas de 1920 × 1200 pixels.

Alterações posteriores deverão ser justificadas por requisitos de legibilidade, composição ou experiência do usuário.

### 3.6. Aprovação humana

A aprovação técnica de um componente não implica automaticamente aprovação estética.

As decisões definitivas de design permanecem sob responsabilidade do usuário.

## 4. Fase 4.2.1 — Menu lateral funcional, iconografia e navegação

### Objetivo

Desenvolver e homologar um componente de navegação lateral consistente, reutilizável e funcional.

### Escopo

- Revisão da iconografia SVG existente.
- Avaliação de ícones próprios ou bibliotecas compatíveis.
- Padronização de dimensões e espessura dos traços.
- Menu recolhido como estado inicial.
- Menu expandido sob demanda.
- Navegação por ícones no estado recolhido.
- Identificação textual no estado expandido.
- Alinhamento entre ícones e rótulos.
- Indicação da página ativa.
- Estados de interação.
- Tooltips.
- Botões e bookmarks.
- Preservação do contexto dos filtros.
- Acessibilidade.

Priorizar expansão por sobreposição, evitando duplicação ou reposicionamento desnecessário dos componentes analíticos.

A navegação deverá ser validada utilizando destinos reais ou páginas experimentais claramente identificadas.

Não simular ações inexistentes como se fossem funcionais.

A arquitetura definitiva de todas as páginas não precisa ser estabelecida nesta etapa.

### Entregáveis

- Menu lateral funcional.
- Estados recolhido e expandido.
- Conjunto de ícones padronizados.
- Documentação de implementação.
- Evidências de navegação.
- Capturas de tela.
- Registro das limitações técnicas.

### Critérios de conclusão

- O menu expande e recolhe corretamente.
- Os destinos implementados são acessíveis.
- A página ativa é identificada.
- Os ícones são consistentes e legíveis.
- Os estados de interação correspondem a funções reais.
- Os filtros são preservados conforme o comportamento definido.
- O componente pode ser reutilizado nas próximas páginas.
- O acabamento visual é submetido à avaliação humana.

### Registro de execução — Fase 4.2.1

Foi montado um laboratório PBIR com a página `LAB · Menu funcional`, botões de navegação para páginas do relatório e bookmarks que alternavam a visibilidade do menu. A página experimental de retorno permitiu exercitar ida e volta. Depois de encerrar a experimentação, o usuário aprovou consolidar o relatório ativo em uma página: a do menu funcional, renomeada `Visão geral` e configurada como inicial. A consolidação foi salva, reaberta e atualizada no Desktop sem erro; seus visuais renderizaram. O encerramento técnico da Fase 4.2.1 está concluído no escopo da página única. Propostas e páginas experimentais anteriores foram retiradas do relatório ativo, com histórico preservado no Git, relatórios e evidências. Os próximos componentes serão incluídos progressivamente em `Visão geral`; páginas analíticas reais serão construídas na Fase 4.3.

No Desktop, expansão e recolhimento foram testados com `Doença` selecionada (17.605 registros), e a seleção foi preservada ao alternar o menu. No laboratório, o destino abriu sem receber a seleção da origem: o filtro é local à página. Um tooltip de `LAB · Consolidada` apareceu. O contraste do botão de retorno foi corrigido e validado visualmente; uma duplicata obsoleta foi removida e controles receberam ordem de tabulação distinta. Após corrigir o schema PBIR, o Desktop reabriu a página única, atualizou os dados sem erro, renderizou os visuais e salvou o estado. Duas capturas a 40% foram revisadas. A revisão independente posterior aos testes no Desktop não apontou bloqueios para o encerramento técnico. Foco/acessibilidade e contraste permanecem ressalvas, e a identidade visual aguarda avaliação do usuário.

O snapshot `snapshot-cc577a9d48b9fb090f0d2e7b` tem 624.852 linhas em `FatoCAT`, com hash válido no manifesto. A página filtra `DimCalendario[AnoMes]` para janeiro–setembro/2026 e usa `Registros de CAT = COUNTROWS(FatoCAT)`, totalizando 624.843. A recontagem por data de ocorrência encontrou 9 registros em outubro parcial. A classificação anatômica reconcilia os totais: 525.062 elegíveis e 99.781 não elegíveis no recorte jan–set, mais 8 e 1, respectivamente, em outubro, resultam em 525.070 elegíveis e 99.782 não elegíveis no snapshot integral. A diferença decorre do recorte temporal, sem ajuste de regra ou deduplicação. Os 19 testes da suíte documental passaram na execução anterior; as validações finais desta consolidação ainda precisam ocorrer.

A execução da página única foi homologada; não se atribui funcionalidade aos destinos que ainda não correspondem a páginas reais. A atualização, renderização e persistência após fechar/reabrir foram confirmadas. Permanecem ressalvas de legibilidade para itens indisponíveis, foco/acessibilidade integral e contraste; a revisão estética final cabe ao usuário. A sincronização entre páginas analíticas reais fica para a Fase 4.3, quando os destinos existirem. O relatório registra evidências e limites em [Fase 4.2.1](../relatorios/fases/fase-4-2-1.md).

Na revisão independente da consolidação, após os testes no Desktop, não foram encontrados bloqueios para concluir tecnicamente a Fase 4.2.1 no escopo de uma página. A revisão não aprova a estética e não substitui a avaliação do usuário; foco/acessibilidade e contraste seguem ressalvas. Na etapa experimental anterior, o contraste do botão de retorno com fundo preto opaco e texto branco foi aceito no Desktop, a duplicata visual 310 foi removida e os 12 controles receberam `tabOrder` distintos. A semelhança de duas setas e a limitação de acessibilidade continuam registradas.

As páginas analíticas reais e a política de sincronização de filtros entre elas serão tratadas na Fase 4.3. Procedimento para adicionar destinos: primeiro aprovar a arquitetura de informação e construir cada página com conteúdo analítico válido; não criar páginas vazias para sustentar botões. Depois, associar cada item do menu a uma página existente, definir e sinalizar o estado ativo, escolher explicitamente quais filtros serão sincronizados e quais permanecerão locais, e testar cada rota e retorno com os contextos de filtro previstos. Por fim, validar renderização, foco, contraste e persistência no Desktop, revisar evidências e atualizar a documentação do componente. Até que os destinos existam, os itens correspondentes devem permanecer identificados como indisponíveis e sem ação enganosa.

## 5. Fase 4.2.2 — Cartões, filtros e componentes analíticos reutilizáveis

### Objetivo

Elevar a qualidade dos componentes de interface, aproximando o relatório da linguagem visual das referências originais.

### Escopo

Desenvolvimento e experimentação de:

- Cartões de indicadores utilizando HTML Content ou solução equivalente.
- Indicadores com iconografia.
- Cartões com informações contextuais.
- Barras de progresso.
- Minigráficos, quando analiticamente pertinentes.
- Segmentadores modernos.
- Painel de filtros.
- Identificação de filtros ativos.
- Limpeza de seleções.
- Rankings personalizados.
- Séries temporais estilizadas.
- Gráficos de composição.
- Tooltips.
- Estados sem dados.

Avaliar o uso de Deneb e SVG para componentes que demandem maior liberdade visual.

Substituir rótulos técnicos expostos ao usuário por nomes compreensíveis.

Avaliar a disponibilidade de descrições das atividades econômicas e ocupações, sem inventar classificações ou significados.

Padronizar a utilização de cores nos gráficos, distinguindo categorias, destaques e estados de seleção.

### Entregáveis

- Biblioteca experimental de componentes.
- Cartões reutilizáveis.
- Filtros funcionais.
- Especificações de gráficos personalizados.
- Medidas de apresentação organizadas.
- Capturas e documentação técnica.

### Critérios de conclusão

- Evolução visual perceptível em relação aos componentes anteriores.
- Indicadores consistentes com as medidas homologadas.
- Filtros acessíveis e funcionais.
- Ausência de elementos cortados ou sobrepostos.
- Legibilidade adequada.
- Comportamento consistente sob diferentes contextos de filtro.
- Performance aceitável.
- Separação entre medidas analíticas e medidas de apresentação.

### Registro de execução e encerramento técnico — Fase 4.2.2

Os quatro cartões renderizaram no PBIP principal, que foi salvo, fechado, reaberto e atualizado com o snapshot local válido. Os valores foram reconciliados no contexto inicial (624.843 registros, 84,0% de cobertura, 525.062 elegíveis e 99.781 fora da silhueta) e com `Doença` (17.605, 44,1%, 7.767 e 9.838, respectivamente). Os filtros de tipo, período, CNAE e CBO tiveram seleção, limpeza e resposta observadas individualmente. Também foram verificados período + `Doença` (2.132 registros), CNAE `0011` (1 registro, 1 elegível e 0 fora), CNAE `0011` + janeiro (mensagens de ausência de dados nos quatro cartões) e ranking anatômico com `Mãos` (174.698). O subtítulo de cobertura esclarece que o indicador ignora a seleção anatômica. Quatro capturas finais do Desktop foram revisadas. A revisão independente final não apontou bloqueantes; 32 testes aplicáveis passaram.

O Performance Analyzer foi executado uma vez: HTML 279–280 ms, linha nativa 330 ms, Deneb 287 ms e visuais nativos 322–326 ms. Não havia baseline equivalente, portanto não se conclui sobre ganho ou regressão de desempenho. Permanecem limitações do rótulo `All`, rolagem, cenários e combinações de filtro não testados, além da avaliação estética, reservada ao usuário. O Gitleaks não encontrou vazamentos no conteúdo preparado. O relatório consolidado e as evidências estão em [Fase 4.2.2](../relatorios/fases/fase-4-2-2.md).

## 6. Fase 4.2.3 — Representação anatômica interativa

### Direcionamento do usuário

O usuário interrompeu as experimentações de uma nova geometria anatômica, considerou os resultados insatisfatórios e confirmou como aceitável a representação que já existia antes da fase. Essa geometria foi preservada e a exigência tridimensional retirada. Após homologação manual e ajustes feitos pelo usuário diretamente no relatório, o usuário confirmou que o resultado atual está correto. A fase está encerrada tecnicamente; o aceite geral não enumera separadamente todos os cenários de interação nem constitui aprovação da identidade estética global.

### Escopo

Inspecionar o visual existente e completar apenas o que estiver pendente, preservando a página única `Visão geral`, o menu funcional, os cartões HTML, os filtros e gráficos, o modelo semântico e a configuração local do snapshot. Não reconstruir componentes que já funcionem corretamente.

- Vistas anterior e posterior da representação existente.
- Mapeamento de regiões para categorias anatômicas.
- Intensidade cromática orientada pelos dados e legenda quantitativa.
- Seleção de regiões, seleção múltipla quando viável e limpeza da seleção.
- Tooltips, filtragem cruzada e resposta aos filtros externos.
- Integração com os demais componentes e aproveitamento da área disponível.
- Remoção de barras de rolagem internas desnecessárias, preservando a geometria.
- Verificação de performance e persistência após salvar e reabrir o PBIP.

### Regras analíticas obrigatórias

- A unidade de contagem permanece registros de CAT.
- Não inferir lateralidade, que não está disponível na fonte homologada.
- Uma região bilateralmente representada nas vistas anterior e posterior deve manter uma identidade analítica única; as duas formas não podem duplicar registros.
- Preservar os denominadores anatômicos homologados, as categorias não representáveis e os contextos de filtro.
- Preservar o modelo dimensional e a Composição Analítica B.
- Reutilizar medidas DAX existentes, salvo justificativa documentada e validada.
- Reconciliar contagens e denominadores com agregações independentes nos contextos pertinentes.

### Critérios de conclusão

- Revisão estrutural, modelo de dados e agregações independentes realizados pelo Codex; registrar separadamente o resultado e o escopo dessas verificações.
- A homologação visual e interativa é predominantemente manual pelo usuário, com aprovação final do estado do relatório registrada sem ampliar o aceite a casos não mencionados.
- Documentar cenários confirmados individualmente e identificar quando a aprovação reportada é geral, sem lista detalhada de interações.
- Preservar a geometria original, uma identidade analítica por grupo entre vistas equivalentes, os denominadores homologados e a configuração local do snapshot.
- Executar regressão automatizada, revisão independente e Gitleaks no conjunto final; registrar limites e cenários não confirmados individualmente.
- Avaliação estética definitiva da identidade global continua reservada ao usuário.
## 7. Fase 4.2.4 — Consolidação do Design System e backgrounds

### Objetivo

Transformar os componentes homologados em um sistema visual consistente e reutilizável.

### Escopo

Consolidar:

- Paleta de cores.
- Tipografia.
- Escala de espaçamentos.
- Grid.
- Margens.
- Arredondamentos.
- Bordas.
- Superfícies.
- Iconografia.
- Estados de interação.
- Componentes de navegação.
- Cartões.
- Filtros.
- Gráficos.
- Representação anatômica.
- Tema JSON.

### Estratégia de backgrounds

Manter dois níveis de estrutura visual:

1. Background base, contendo os elementos estáticos comuns às páginas.
2. Background específico, adaptado à distribuição de componentes de cada área analítica.

Os backgrounds deverão possuir fontes editáveis, preferencialmente SVG, e versões compatíveis com o Power BI.

Não incorporar à imagem elementos que precisem responder aos dados ou receber interações.

O background não deverá limitar todas as páginas à mesma distribuição de visuais.

Avaliar a aplicação efetiva dos fundos no Desktop, considerando alinhamento, escala, nitidez, manutenção e compatibilidade.

### Entregáveis

- DESIGN.md consolidado.
- Tokens de design.
- Tema JSON.
- Biblioteca de componentes.
- Background base.
- Backgrounds específicos experimentais.
- Arquivos-fonte editáveis.
- Guia de criação de novas páginas.

### Critérios de conclusão

- Identidade visual aprovada.
- Componentes consistentes entre si.
- Recursos documentados e reutilizáveis.
- Backgrounds testados no Desktop.
- Procedimentos de adaptação definidos.
- Ausência de dependências desnecessárias.

## Fase 4.2.5 — Pesquisa de fontes e enriquecimento analítico

### Posicionamento

Etapa futura, prevista após a consolidação do Design System na Fase 4.2.4 e antes da construção das páginas analíticas definitivas na Fase 4.3. Seu escopo detalhado e autorização de início dependem de decisão posterior do usuário. Registrar esta etapa não autoriza iniciar a pesquisa, incorporar fontes ou alterar dados e modelo.

### Objetivos gerais a detalhar antes do início

- Investigar referências oficiais para códigos e classificações já existentes.
- Avaliar fontes complementares e possibilidades de enriquecimento das dimensões.
- Investigar disponibilidade e qualidade de informações adicionais.
- Avaliar possibilidades analíticas compatíveis com a população, cobertura e unidade dos dados.
- Documentar fontes, licenças, cobertura e limitações.
- Apresentar opções de integração para aprovação humana antes de qualquer incorporação.
## 8. Fase 4.3 — Construção das páginas analíticas

### Objetivo

Construir as páginas do dashboard utilizando os componentes previamente homologados.

### Planejamento

Antes da implementação, apresentar ao usuário uma proposta de arquitetura de informação.

Avaliar possíveis áreas:

- Visão geral.
- Anatomia.
- Evolução temporal.
- Atividades econômicas.
- Ocupações.
- Perfil demográfico.
- Natureza das lesões.
- Agentes causadores.
- Metodologia e fontes.

Essas áreas são possibilidades, não uma lista obrigatória.

A quantidade e a composição das páginas deverão ser definidas de acordo com a relevância analítica e a qualidade dos dados disponíveis.

Evitar páginas redundantes ou indicadores sem finalidade clara.

### Escopo

- Aplicação da identidade visual.
- Reutilização do menu lateral.
- Aplicação dos backgrounds.
- Reutilização dos cartões.
- Integração dos filtros.
- Construção dos gráficos.
- Integração anatômica.
- Navegação.
- Organização das informações.
- Documentação metodológica.

A fase poderá ser subdividida conforme a quantidade e a complexidade das páginas aprovadas.

### Entregáveis

- Arquitetura de informação aprovada.
- Páginas analíticas implementadas.
- Navegação integrada.
- Componentes reutilizados.
- Evidências visuais e funcionais.

### Critérios de conclusão

- Páginas consistentes com o Design System.
- Indicadores analiticamente corretos.
- Navegação funcional.
- Ausência de redundâncias desnecessárias.
- Filtros e interações coerentes.
- Performance adequada aos contextos avaliados.
- Aprovação humana da composição das páginas.

## 9. Fase 5 — Homologação geral

### Objetivo

Avaliar o relatório como um produto completo, identificando falhas, limitações e oportunidades de evolução.

### Fase 5.1 — auditoria e inventário

Em 07/12/2026, foi concluída a auditoria estrutural e documental do relatório salvo: três páginas, dependências PBIR/TMDL, bookmarks, navegação, filtros, mapa, tooltips, objetos potencialmente ociosos e linha de base de armazenamento. Os arquivos PBIR passaram pela leitura sintática e as referências estáticas verificadas não apresentaram destinos ou campos órfãos. A auditoria também registrou limites do validador offline, pendências de Desktop e a defasagem do catálogo DAX de 47 para 68 declarações no TMDL atual. O usuário ainda deve avaliar as recomendações do [inventário](../relatorios/fases/fase-5-1.md). A homologação funcional, visual e de performance continua manual; esta etapa não iniciou a Fase 5.2 e não autorizou exclusões.

### Homologação analítica

- Reconciliação das contagens.
- Validação das medidas DAX.
- Denominadores.
- Contextos combinados.
- Filtros temporais.
- Rankings.
- Categorias desconhecidas.
- Indicadores demográficos.
- Representação anatômica.
- Regras de negócio.
- Coerência metodológica.

### Homologação funcional

- Navegação.
- Menu lateral.
- Bookmarks.
- Segmentadores.
- Limpeza de filtros.
- Filtragem cruzada.
- Tooltips.
- Seleções anatômicas.
- Preservação de contexto.
- Estados sem dados.
- Atualização do modelo.
- Salvamento e reabertura.

### Homologação visual

- Consistência da identidade.
- Hierarquia tipográfica.
- Alinhamentos.
- Espaçamentos.
- Contraste.
- Acessibilidade.
- Legibilidade.
- Escalas de exibição.
- Backgrounds.
- Ausência de elementos cortados.
- Originalidade e qualidade de UI/UX.

### Homologação de performance

Avaliar:

- Atualização do modelo.
- Tempo de carregamento das páginas.
- Renderização dos visuais.
- Resposta às seleções.
- Consultas DAX.
- Consumo de recursos.
- Complexidade dos componentes.

Distinguir medições observacionais de benchmarks controlados.

Não estabelecer ganhos de performance sem evidências comparáveis.

### Homologação técnica e documental

- Integridade do PBIP.
- Configuração local do snapshot.
- Portabilidade.
- Licenciamento.
- Proteção dos dados.
- Ausência de dados pessoais nas evidências.
- Gitleaks.
- Testes automatizados.
- Documentação.
- Reprodutibilidade.
- Revisão independente.

### Entregáveis

- Relatório de homologação geral.
- Matriz de testes.
- Evidências.
- Lista de limitações.
- Classificação dos problemas encontrados.
- Recomendações de continuidade.
- Parecer técnico sobre a maturidade do relatório.

### Critérios de conclusão

A fase será encerrada quando as validações planejadas forem executadas e suas evidências documentadas.

Problemas remanescentes deverão ser classificados e apresentados ao usuário.

O encerramento da homologação não implica automaticamente publicação ou encerramento definitivo do projeto.

## 10. Checkpoint estratégico após a Fase 5

Após a homologação geral, o usuário avaliará a maturidade do relatório e decidirá seu próximo direcionamento.

Possibilidades:

- Encerrar definitivamente o desenvolvimento do relatório.
- Realizar refinamentos adicionais.
- Expandir as áreas analíticas.
- Incorporar novas competências.
- Investigar novas fontes de dados.
- Preparar uma versão para portfólio.
- Publicar o relatório.
- Estabelecer uma rotina de atualização.

Nenhuma dessas possibilidades está previamente autorizada.

Não estabelecer automaticamente uma Fase 6.

A continuidade dependerá de uma decisão estratégica específica do usuário.

A eventual resposta do INSS sobre os arquivos e sobreposições da fonte deverá ser avaliada quando recebida, sem interromper automaticamente o desenvolvimento atual.

## 11. Governança de execução

Todas as etapas deverão respeitar o AGENTS.md e as configurações multiagente vigentes.

### Metodologia permanente de homologação

O Codex implementa alterações e executa validações técnicas, estruturais, analíticas e automatizadas pertinentes. A maioria dos testes de aparência e interação no Power BI Desktop é realizada manualmente pelo usuário. Os resultados devem indicar quem executou cada verificação, reproduzir apenas os cenários efetivamente relatados e distinguir aprovação geral do estado do relatório de confirmação individual de uma interação. Não inferir que um cenário específico foi testado apenas porque o usuário aprovou o resultado atual.

O orquestrador será o modelo e o reasoning effort selecionados na sessão principal.

A delegação será seletiva, conforme necessidade e complexidade.

A revisão independente deverá avaliar as evidências relevantes à fase, evitando limitar-se à integridade estrutural dos arquivos.

Não modificar unilateralmente a governança dos agentes.

## 12. Governança de versionamento

Ao concluir cada etapa:

1. Atualizar os documentos pertinentes.
2. Registrar decisões, alterações e limitações.
3. Executar os testes aplicáveis.
4. Realizar a revisão independente.
5. Executar o Gitleaks.
6. Realizar o commit local em português do Brasil.
7. Executar o exportador documental.
8. Validar a correspondência entre HEAD, manifesto, pasta e ZIP.

Preservar as configurações específicas da máquina fora dos commits.

Não realizar push, merge ou publicação sem autorização.

## 13. Gestão de pendências

Classificar os problemas identificados em:

- Bloqueantes.
- Importantes.
- Melhorias.
- Atividades destinadas a fases futuras.

Uma pendência deverá impedir o encerramento de uma fase quando comprometer seus objetivos ou critérios de conclusão.

Atividades pertencentes a fases posteriores não deverão bloquear desnecessariamente a entrega atual.

Não declarar como homologadas funcionalidades não testadas.

Evitar ciclos indefinidos de refinamento sem avaliação humana.

## 14. Evolução do plano

Este documento deverá ser mantido como referência permanente.

Atualizações são permitidas quando houver:

- Decisões do usuário.
- Limitações técnicas comprovadas.
- Novos requisitos aprovados.
- Resultados de homologação.
- Necessidade justificada de subdivisão de fases.

Alterações relevantes deverão ser registradas e justificadas.

O planejamento orienta o desenvolvimento, mas não substitui a avaliação humana ou a autorização para iniciar novas etapas.

## 15. Sequência vigente

| Fase | Descrição | Situação inicial |
|---|---|---|
| 4.1.1 | Consolidação da direção visual | Encerrada tecnicamente |
| 4.2.1 | Consolidação do relatório e homologação final | Tecnicamente concluída no escopo de página única; revisão pós-Desktop sem bloqueios; foco/contraste e estética reservados à avaliação do usuário; destinos e sincronização de filtros na Fase 4.3 |
| 4.2.2 | Cartões, filtros e componentes | Encerrada tecnicamente; revisão independente sem bloqueantes e 32 testes aplicáveis aprovados; Gitleaks sem vazamentos no conteúdo preparado; avaliação estética reservada ao usuário |
| 4.2.3 | Representação anatômica interativa sobre geometria original | Encerrada tecnicamente após aprovação manual reportada pelo usuário; cenários individuais não enumerados constam como não confirmados |
| 4.2.4 | Design System e backgrounds | Encerrada tecnicamente com recursos separados; aplicação futura requer homologação |
| 4.2.5 | Pesquisa de fontes e enriquecimento analítico | Integração v3 homologada manualmente pelo usuário; encerramento técnico condicionado às verificações finais desta entrega. Não autoriza automaticamente a Fase 4.3 |
| 4.3 | Construção das páginas analíticas | Arquitetura consolidada em três páginas — Visão geral, UF e Metodologia e fontes. As Fases 4.3.3, 4.3.4 e 5.2 estão encerradas com homologação manual reportada; a Fase 5.3 consolida a documentação definitiva do Power BI. |
| 4.3.4 | Segmentadores de período e barra de filtros aplicados | Encerrada tecnicamente após homologação manual reportada pelo usuário nas páginas Visão geral e UF; verificações estruturais e suíte de testes registradas no relatório da fase. |
| 5 | Homologação geral e encerramento Power BI | Fase 5.2 homologada manualmente; Fase 5.3 encerrada documentalmente após verificações finais, commits locais e exportação. |
| 5.1 | Auditoria e inventário | Relatório documental concluído; o usuário ainda deve avaliar candidatos e executar o checklist manual no Desktop. |
| 5.2 | Limpeza e otimização | Concluída; nove pares removidos, geometria simplificada aplicada e PBIP homologado manualmente pelo usuário. |
| 5.3 | Encerramento definitivo da versão Power BI | Concluída; documentação, testes de encerramento, Gitleaks, dois commits locais e exportações documentais validadas. |
| Checkpoint | Continuidade do projeto com uma versão Web local | O usuário autorizou o planejamento da Fase 6.0 no mesmo repositório e com o snapshot homologado. |
| 6.0 | Inventário, pesquisa e planejamento Web | Concluída para avaliação do usuário. [Proposta e decisões](../../web/README.md) |
| 6.1 | Fundação e recorte funcional | Protótipo Web local disponível para avaliação manual. [Relatório](../relatorios/fases/fase-6-1.md) |
| 6.2 | Dashboard integrado e homologação Web | Proposta condicionada à entrega e avaliação da Fase 6.1. |
| 6.2.1 | Exploração criativa da interface Web | Três propostas em laboratório local para avaliação visual. [Relatório](../relatorios/fases/fase-6-2-1.md) |
| 6.2.2 | Proposta integrada B+C | Direção visual premium e refinamentos aprovados. [Relatório](../relatorios/fases/fase-6-2-2.md) |
| 6.2.3 | Complementação metodológica e consolidação Web | CAT 2026 promovido à rota principal. Consolidação aprovada manualmente conforme relato do usuário de 08/12/2026. [Relatório](../relatorios/fases/fase-6-2-3.md) |
| 6.3 | Homologação Web | Encerrada. O usuário reportou o aceite manual da versão definitiva em 08/12/2026. [Relatório](../relatorios/fases/fase-6-3.md) |
| 6.4 | Destilação de conhecimento técnico e visual | Encerrada. Acervo externo verificado a partir do commit Web homologado. [Relatório](../relatorios/fases/fase-6-4.md) |
| 7 | Comparação técnica, analítica e visual | Protocolo aprovado e evidências do piloto 7.2 preservadas. A coleta formal de desempenho fica fora do escopo da preparação do portfólio. |
| 7.1 | Preparação do estudo comparativo | Encerrada com aprovação, amostragem inicial ajustada e critérios de ampliação simétrica. [Relatório](../relatorios/fases/fase-7-1.md) |
| 8 | Material de portfólio e LinkedIn | Vitrine local para revisão. O recorte compara design, navegação, filtros e interação nas versões homologadas. [Preparação do portfólio](../relatorios/fases/fase-8.md) |

O desenvolvimento da versão Power BI está encerrado. As páginas ativas são `Visão geral`, `UF` e `Metodologia e fontes`. A Fase 5.3 consolida a documentação e a homologação comunicada pelo usuário. A Fase 6.0 apresenta a proposta para uma segunda implementação local, com equivalência analítica e a mesma identidade cromática. A implementação depende de aprovação. [Fase 6.0](../relatorios/fases/fase-6-0.md)


O snapshot v3 foi integrado ao PBIP principal e homologado manualmente pelo usuário. A aprovação cobre o estado geral, os filtros e a ausência percebida de regressões, sem confirmar individualmente todos os cenários. Permanecem as ressalvas de proveniência, vigência e termos das referências; ver [relatório](../relatorios/fases/fase-4-2-5.md) e [inventário de referências](../pesquisas/fase-4-2-5-referencias.md).


O parágrafo acima registra o checkpoint da Fase 4.2.5 e as condições de encerramento descritas naquele relatório. A afirmação de que a Fase 4.3 não havia começado é histórica; a arquitetura e as autorizações posteriores foram registradas nas atualizações 4.3.0 e 4.3.3 abaixo. As ressalvas de proveniência e vigência permanecem no [relatório da Fase 4.2.5](../relatorios/fases/fase-4-2-5.md).


### Planejamento 4.3.0

O usuário aprovou a construção inicial das oito páginas, sem combinação ou exclusão nesta etapa. A execução segue 4.3.1 Anatomia, 4.3.2 Atividades, 4.3.3 Perfil, 4.3.4 Geografia, 4.3.5 Características, 4.3.6 Evolução, 4.3.7 Metodologia, 4.3.8 Visão geral e navegação, 4.3.9 avaliação crítica; cada etapa requer autorização. [Plano detalhado](../arquitetura/fase-4-3-0-plano.md).

### Execução 4.3.1 — Anatomia

A página Anatomia experimental foi preservada, mas a Fase 4.3.1 está suspensa para revisão arquitetural, sem homologação. Ver [relatório](../relatorios/fases/fase-4-3-1.md). A sequência de páginas especializadas está temporariamente suspensa.

### Exploração 4.3.1.1 — Visão geral QHD

A proposta experimental QHD 2560 × 1440 foi rejeitada e retirada do relatório ativo. As páginas Anatomia e QHD não foram aprovadas. A decisão posterior consolida a Visão geral manual em 1920 × 1200 como referência aceita pelo usuário. A arquitetura de oito páginas permanece somente como histórico e está suspensa para revisão; nenhuma página complementar está automaticamente autorizada. [Relatório](../relatorios/fases/fase-4-3-1-1.md).

### Entrega 4.3.2.1 — Página UF e Shape Map

A página UF foi preparada no PBIP e o usuário autorizou o commit da entrega. Essa autorização não equivale a aprovação estética ou a confirmação funcional de cada interação. O estado estrutural salvo contém 29 visuais, incluindo Shape Map e gráficos por região do empregador, sexo e mês; não contém tabela de conferência. O título do gráfico vinculado a `DimSexo[sexo_original]` foi corrigido para `Registros de CAT por sexo`. A fonte cartográfica inicial tinha risco de correspondência e foi substituída no refinamento descrito no relatório. Ver [relatório](../relatorios/fases/fase-4-3-2-1.md).

**Atualização de encerramento — 04/12/2026.** O usuário aprovou visualmente a versão consolidada da página UF com Shape Map, paleta Laranja Industrial e alternância proposta entre mapa e ranking. A versão consolidada substitui a antiga página UF após backup local verificável e revisão de dependências; a Visão geral foi preservada. A comparação independente confirmou 27/27 nomes oficiais, 27 códigos IBGE únicos e zero UF sem correspondência, em malha com 15 MultiPolygon e 12 Polygon. Agregação independente do snapshot v3 no contexto jan–set/2026 fecha 624.843 registros: 602.404 em UFs identificadas, 22.439 sem informação geográfica e zero sem correspondência; SP = 210.843 (33,7434% do total). A localização é cadastral do empregador.

A aprovação visual não confirma por si só que cada comportamento tenha sido testado separadamente. Registrar como pendentes até haver evidência: alternância após seleções cruzadas e possível seleção residual ao ocultar o visual; preservação de seleções dos segmentadores e independência dos bookmarks do menu; tooltips de UF/região/contagem/percentual; filtros combinados; aparência para ausência geográfica e legenda; persistência após salvar/reabrir. A revisão do escopo, os resultados estruturais e as limitações estão no [relatório atualizado](../relatorios/fases/fase-4-3-2-1.md).

### Decisão de consolidação após revisão manual — 03/12/2026

O usuário não aprovou as experiências de página Anatomia e de Visão geral QHD. Reconstruiu manualmente a página principal em 1920 × 1200, indicada no PBIP como `Duplicate of Visão geral`, e aprovou essa versão como referência visual. Autorizou consolidar o relatório nessa única página, chamada `Visão geral`, mantendo o planejamento de 4.3.0 como histórico e suspendendo as demais páginas especializadas. A arquitetura complementar será discutida posteriormente. Após a integração dos filtros ao menu e a padronização dos ícones, o usuário considerou aceitável o estado atual. Não se presume que cada interação tenha sido validada individualmente. A composição visual passa a ser conduzida pelo usuário, com apoio técnico do Codex em medidas, componentes personalizados e validações.

### Arquitetura inicial de três páginas — decisão de 04/12/2026

Em 04/12/2026, o usuário decidiu trabalhar inicialmente com `Visão geral`, `UF` e `Metodologia e fontes`. A consolidação da página UF descrita acima integra esse escopo. Naquele momento, Metodologia ainda dependia de planejamento e direcionamento. A atualização de 05/12/2026, abaixo, registra seu estado aprovado e substitui a pendência de implementação. A arquitetura histórica de oito páginas do plano 4.3.0 permanece apenas como histórico. A sequência ainda termina na Fase 5 e no checkpoint de decisão estratégica; não cria nem autoriza uma Fase 6.

### Consolidação manual aceita — atualização de 03/12/2026

O usuário não aprovou as propostas experimentais de Anatomia e Visão geral QHD. Reconstruiu manualmente a página principal em 1920 × 1200 e considerou aceitável a versão única `Visão geral` após integração dos quatro filtros ao menu e ampliação dos ícones para 65 × 65 px. A consolidação preserva o identificador da página manual, seus elementos analíticos, o modelo, a geometria e a configuração do snapshot. A aprovação geral não implica que todas as interações tenham sido individualmente confirmadas. A experimentação visual passa a ser conduzida pelo usuário, com apoio técnico do Codex. A arquitetura de páginas complementares permanece suspensa para decisão posterior. Consulte o [inventário ativo](../design/fase-4-2-4/inventario-ativo.md), o [índice](../projeto.md) e o [relatório da consolidação](../relatorios/fases/fase-4-3-1-1.md).

### Fase 4.3.3 — Metodologia e fontes

O usuário autorizou e aprovou a terceira página editorial, `Metodologia e fontes`, no estado atualmente salvo, após realizar ajustes manuais diretamente no relatório. A composição final contém cartões superiores HTML alinhados à página Visão geral, seis cartões HTML de etapas individuais, quatro cartões HTML de qualidade e quatro blocos editoriais nativos em duas colunas e duas linhas. A caixa de texto “Do dado público à análise” é independente. Os cartões de etapas usam identificadores 16 px, títulos 20 px e descrições 22 px; os subtítulos finais de versão foram removidos dos cartões superiores/de qualidade. Os quatro blocos inferiores preservam conteúdo, ressalvas e links oficiais.

O estado estrutural observado no PBIP salvo em 05/12/2026 registra três páginas, nesta ordem: `Visão geral`, `UF` e `Metodologia e fontes`. A aprovação comunicada é da página como um todo; não se inferem testes individuais de filtros, menu, bookmarks, links ou persistência no Desktop. As verificações estruturais, a reconciliação dos indicadores e os resultados de encerramento constam no [relatório](../relatorios/fases/fase-4-3-3.md). A Fase 5 permanece planejada e não é iniciada automaticamente.

### Fase 4.3.4 — Segmentadores de período e barra de filtros aplicados

Em 07/12/2026, o usuário reportou a homologação manual do período e da barra de filtros nas páginas `Visão geral` e `UF`. Os dois segmentadores usam `DimCalendario[Mes]`, com nomes completos em português e ordenação por `MesNumero`; o filtro de página `AnoMes` mantém o recorte de `2026-01` a `2026-09`. A seleção múltipla foi preservada. A medida compartilhada exibe o nome completo de uma única seleção e a quantidade de meses quando há múltiplos valores, mantendo a distinção entre o recorte-base e filtros adicionais.

As verificações estruturais analisaram 127 arquivos JSON PBIR e confirmaram os dois vínculos, o modo Dropdown, a ordenação do calendário e os filtros de página Jan–Set/2026. A suíte Python executou 104 testes sem falhas; 1 foi ignorado por limitação do symlink no sistema de arquivos. A validação visual e funcional reportada é do usuário; o Desktop não foi automatizado pelo Codex. O registro completo está no [relatório da Fase 4.3.4](../relatorios/fases/fase-4-3-4.md).

O número 4.3.4 nesta atualização identifica o fechamento funcional da arquitetura ativa de três páginas. A etapa “4.3.4 Geografia” listada no planejamento histórico 4.3.0 pertence à proposta de oito páginas suspensa; não foi reativada por este encerramento.

## Fase 5.2 — Limpeza e otimização, 07/12/2026

A limpeza autorizada foi executada sobre o commit `82d50e5b52b8618a16816536cc0db23f75976488`. Os três cartões sem referências foram removidos, `Explorar por` foi retirado e o PBIP anterior foi arquivado. O tooltip do mapa inclui a região brasileira; as 68 medidas originais, relacionamentos e datas automáticas foram preservados. O catálogo atual contempla 69 medidas.

Foram excluídos somente os nove pares autorizados, após revalidação de inventário, checksums e regenerabilidade: 636.168.987 bytes lógicos. O espaço livre medido em D: aumentou 636.207.104 bytes. Dados brutos, contratos, snapshots v2/v3, publicação ativa e os outros dois pares de cache foram preservados.

A geometria simplificada está aplicada no caminho referenciado pelo Shape Map; a original permanece em `powerbi/recuperacao-fase-5-2/`. Os 27 códigos, nomes e regiões correspondem estruturalmente à dimensão. Em 07/12/2026, o usuário informou que homologou manualmente o PBIP e confirmou o funcionamento do relatório. O [relatório da Fase 5.2](../relatorios/fases/fase-5-2.md) registra verificações, limites e recuperação. Os commits locais e exportações documentais encerram as Fases 5.2 e 5.3; a Fase 6 não foi iniciada.

## Fase 6.0 — Planejamento da versão Web, 07/12/2026

As decisões aprovadas são operação local em Windows, organização independente em `web/`, leitura da publicação v3 no lugar, equivalência analítica e preservação da identidade cromática. A proposta recomenda React, TypeScript, Vite e CSS, ECharts para gráficos, SVG para anatomia e mapa, FastAPI local e DuckDB para consultas agregadas. A aprovação da arquitetura e do recorte inicial autoriza a próxima etapa separadamente. [Roadmap e decisões pendentes](../../web/README.md)

## Fase 6.1 — Fundação Web e primeiro recorte funcional

O usuário aprovou a arquitetura e a execução do primeiro recorte. A aplicação Web local usa o snapshot homologado para apresentar indicadores, anatomia e ranking CNAE com filtros combináveis. As validações e a linha de base de desempenho constam do [relatório da Fase 6.1](../relatorios/fases/fase-6-1.md). A homologação manual antecede o commit da fase. A Fase 6.2 continua sujeita a autorização específica.

## Fase 6.2.1 — Laboratório visual Web

A avaliação do protótipo da Fase 6.1 separou o resultado técnico da composição visual, que requer evolução. A autorização da Fase 6.2.1 abrange a exploração de três propostas no laboratório, preservando o painel funcional da raiz. A escolha do design ou a combinação de elementos será decidida pelo usuário antes da consolidação. [Propostas e limitações](../relatorios/fases/fase-6-2-1.md)

## Fase 6.2.2 — Proposta Web integrada

O usuário encaminhou o mockup Laboratório CAT e a referência Finexy e autorizou a execução do briefing do chat de apoio. A nova proposta combina a organização modular de B e a exploração geográfica de C na rota `/premium/`. A adoção definitiva segue em avaliação. [Relatório da fase](../relatorios/fases/fase-6-2-2.md)

## Fase 6.2.3 — Direção visual definitiva e consolidação

O briefing confirma o aceite visual da interface CAT 2026 e dos refinamentos. A versão premium foi promovida à raiz e a Metodologia passou a apresentar a reconciliação da Composição B, as nove etapas de engenharia e o consumo da publicação dimensional pelo Power BI e pela Web. A recuperação do estado pré-consolidação usa uma branch local de checkpoint. Em 08/12/2026, o usuário reportou aprovação manual da implementação definitiva, incluindo os refinamentos e a Metodologia ampliada, e autorizou o encerramento local. [Relatório](../relatorios/fases/fase-6-2-3.md)

## Fase 6.3 — Homologação Web

Foram conferidas as quatro páginas, a equivalência dos resultados expostos, as interações, a legibilidade e a execução local. A composição aprovada foi preservada, com correções localizadas de foco e contraste. O treemap passou a ser carregado quando acionado. Em 08/12/2026, o usuário reportou o aceite manual da versão Web definitiva e autorizou o encerramento. A comparação definitiva depende de autorização em fase própria. [Inventário, evidências e protocolo local](../relatorios/fases/fase-6-3.md)

## Fase 6.4 — Destilação de conhecimento técnico e visual

O acervo independente preserva o acabamento aprovado, as decisões de criação e os padrões técnicos reutilizáveis. As amostras usam dados fictícios, e fontes e geometrias foram referenciadas com sua proveniência. A versão Web homologada permanece no commit de referência `3e2c34c`. [Relatório e organização do acervo](../relatorios/fases/fase-6-4.md)
