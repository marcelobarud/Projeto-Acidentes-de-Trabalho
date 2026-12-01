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
- Representação anatômica bidimensional com aparência tridimensional.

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

Foi montado um laboratório PBIR com a página `LAB · Menu funcional`, botões de navegação para páginas do relatório e bookmarks que alternam a visibilidade dos elementos do menu. A página `LAB · Teste de retorno` serve para verificar a volta à origem. A existência dessas definições foi conferida nos arquivos PBIR; isso é evidência estrutural, não substitui a homologação funcional de cada rota ou estado.

Na navegação manual observada no Power BI Desktop, expansão e recolhimento foram testados com `Doença` selecionada (17.605 registros), e o estado permaneceu na origem após ida e volta. O destino abriu sem receber a seleção da origem: o filtro é local à página, portanto a expectativa de transportar seu contexto não foi atendida. Um tooltip de `LAB · Consolidada` apareceu visualmente. Foram geradas capturas do menu recolhido, expandido e da navegação a 40%, com os painéis de edição recolhidos. O PBIP foi reaberto após salvar e reaberto novamente após ajustes visuais; não está comprovado um salvamento dos últimos ajustes. A identidade visual não foi aprovada definitivamente.

O snapshot foi verificado com 624.852 registros, enquanto o cartão exibiu 624.843, cobertura de 84% e 99.781 não elegíveis. A divergência de 9 registros ainda precisa ser reconciliada. A suíte de exportação documental teve 19 testes aprovados. O Gitleaks passou sobre a versão preparada; deve ser repetido sobre o conteúdo definitivo antes do commit.

Ainda não foram comprovados testes de todas as rotas, propagação dos filtros, todos os tooltips, estados acessíveis, navegação por ícones, comportamento responsivo, acessibilidade, persistência dos ajustes visuais após novo salvamento, reconciliação da divergência ou regressão completa. O Gitleaks precisa ser repetido sobre o conteúdo definitivo antes do commit. O resultado e as pendências estão consolidados em [relatório da Fase 4.2.1](../relatorios/fases/fase-4-2-1.md).

Na revisão independente, o contraste do botão de retorno com fundo preto opaco e texto branco foi aceito e validado no Desktop. A duplicata visual 310 foi removida e os 12 controles receberam `tabOrder` distintos. Retestes com o botão correto selecionado abriram `Início`, B e C; os destinos divergentes registrados antes foram causados pela automação por coordenadas selecionar outro objeto, e não confirmam defeito de rota. Também foram observadas as rotas para `LAB · Consolidada` e ida/volta experimental. Permanecem duas setas semelhantes para ações diferentes. Acessibilidade completa, compartilhamento de filtros, testes das rotas em outros estados e confirmação de captura após os últimos ajustes continuam pendentes.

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

## 6. Fase 4.2.3 — Representação anatômica interativa

### Objetivo

Desenvolver o principal diferencial visual e analítico do projeto: uma representação interativa do corpo humano.

### Diretriz visual

A representação deverá ser bidimensional, com aparência tridimensional obtida por recursos como:

- Volume aparente.
- Gradientes.
- Sombreamento.
- Iluminação.
- Geometria anatômica.
- Acabamento neutro.

Não desenvolver um objeto tridimensional real como requisito desta fase.

Utilizar a imagem de referência do manequim fornecida pelo usuário como orientação estética.

### Escopo

- Representação frontal.
- Representação dorsal.
- Segmentação anatômica.
- Associação entre regiões visuais e categorias da dimensão anatômica.
- Intensidade cromática orientada pelos dados.
- Legenda.
- Tooltips.
- Seleção de regiões.
- Limpeza da seleção.
- Filtragem cruzada.
- Integração com os demais componentes.
- Estados de destaque e seleção.
- Adaptação a diferentes contextos analíticos.

Avaliar Deneb, SVG ou soluções híbridas, considerando as possibilidades reais de integração com o Power BI.

### Regras analíticas obrigatórias

- Não inferir lateralidade inexistente na fonte.
- Não duplicar registros em regiões bilateralmente representadas.
- Preservar os denominadores anatômicos homologados.
- Manter registros não representáveis nos totais correspondentes.
- Preservar a distinção entre participação no total e participação entre registros elegíveis.
- Não atribuir regiões anatômicas sem sustentação nos dados.

### Licenciamento

Utilizar geometria própria ou recursos com licença compatível com o uso pretendido.

Documentar origem, licença e eventuais requisitos de atribuição.

### Entregáveis

- Visual anatômico funcional.
- Vistas frontal e dorsal.
- Especificações editáveis.
- Mapeamento anatômico.
- Legenda cromática.
- Evidências de filtragem cruzada.
- Documentação de manutenção.

### Critérios de conclusão

- Representação visual submetida à aprovação humana.
- Seleções associadas corretamente aos dados.
- Ausência de duplicação analítica.
- Denominadores reconciliados.
- Tooltips informativos.
- Ausência de barras de rolagem internas desnecessárias.
- Integração funcional com os demais visuais.
- Performance avaliada.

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
| 4.2.1 | Menu lateral funcional e iconografia | Parcial; compartilhamento de filtros, acessibilidade completa, demais estados de rotas e confirmação das capturas pendentes; avaliação estética reservada ao usuário |
| 4.2.2 | Cartões, filtros e componentes | Planejada |
| 4.2.3 | Representação anatômica interativa | Planejada |
| 4.2.4 | Design System e backgrounds | Planejada |
| 4.3 | Construção das páginas analíticas | Planejada |
| 5 | Homologação geral | Planejada |
| Checkpoint | Decisão sobre a continuidade do projeto | Pendente |

O planejamento vigente termina na homologação geral e no checkpoint de decisão estratégica.
