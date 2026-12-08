# Plano de avaliação comparativa · Fase 7

## Condições de execução

Usar o mesmo Windows de 16 GB, o mesmo snapshot v3 e a mesma seleção inicial. Registrar CPU, RAM, disco, Windows, perfil de energia, versões de Power BI e navegador, build Web, pacotes, commits, manifesto, zoom e resolução. Fixar as condições de coleta, fechar aplicações alheias e executar uma versão de cada vez. Na Web, medir o build local servido para uso normal. No Desktop, usar o PBIP homologado e seu estado local de importação.

Separar três cenários de cache: primeira preparação, abertura com a aplicação fechada e interação com a aplicação já aberta. Registrar se o cache do sistema operacional foi preservado. Só chamar de cache frio do sistema quando houver procedimento verificável, como reiniciar antes de cada rodada fria. Alternar a ordem das versões entre rodadas. Proposta de amostra: 10 aberturas por versão e regime de cache, 3 aquecimentos descartados e 30 repetições por interação principal. Guardar medições individuais, mediana e p95, com tamanho da amostra e método do percentil. Em amostras pequenas, dar destaque à mediana e à amplitude.

## Tarefas e métricas

| Critério | Método |
|---|---|
| Equivalência | Replicar contextos da [matriz analítica](equivalencia-analitica.md). Registrar valores brutos, partições, denominadores, estados vazios e arredondamento. Classificar divergência como dado, regra, contexto, apresentação ou cobertura de funcionalidade. |
| Consulta | Capturar duração DAX no Performance Analyzer e tempo de execução da consulta SQL no servidor local. Registrar separadamente a parte instrumental que cada ferramenta mede e o número de consultas por ação. |
| Resposta a filtros | Cronometrar da ação até todos os visuais relevantes da tarefa exibirem o novo contexto e aceitarem interação. Usar o mesmo critério observável, por captura de tela temporizada, para as duas versões. Correlacionar com eventos internos para diagnosticar. |
| Inicialização | Medir da abertura do PBIP ou acionamento do processo Web até o primeiro painel correto e utilizável. Se a execução abrir navegador já disponível, registrar esse estado e coletar cenário com navegador fechado. Separar preparação inicial, carga e reabertura. |
| Memória | Coletar em cadência fixa o working set privado do grupo de processos e registrar repouso e pico durante abertura e carga. Contabilizar Power BI, mecanismo do modelo e processos auxiliares atribuíveis. Na Web, contabilizar servidor Python e navegador em perfil isolado. Registrar também a pressão de memória do sistema e o custo incremental em relação ao ambiente ocioso. |
| Armazenamento | Medir bytes lógicos para dados compartilhados, artefatos específicos, build, dependências e caches por versão. Mostrar o total instalado e o incremental por produto. Atribuir o snapshot uma vez ao ambiente compartilhado. Distinguir espaço persistente e arquivos temporários gerados nas execuções. |
| Interatividade | Executar seleção anatômica, filtros combinados, navegação, mapa/ranking e recuperação do estado. Registrar conclusão, passos, erros, comportamento por teclado e clareza do contexto. |
| Responsividade | Testar tarefas a 1366 × 768 e 1920 × 1080, em largura estreita Web proposta de 390 px e com zoom de 200%. Registrar quebras, rolagem, controles ocultos e legibilidade. Onde o Desktop não oferecer condição equivalente, registrar capacidade e limite observados. |
| Liberdade visual | Comparar tarefas de extensão equivalentes, por exemplo, acrescentar um detalhe acessível à anatomia e apresentar o mesmo ranking com uma nova organização. Registrar controle sobre geometria, comportamento, tipografia e recursos necessários. |
| Desenvolvimento e manutenção | Registrar horas efetivas, conhecimentos exigidos, número de áreas afetadas, dependências e verificações para mudanças comparáveis, como adicionar uma dimensão a um filtro ou ajustar um denominador. Distinguir esforço observado, esforço histórico documentado e estimativa. |

## Evidência e apresentação

Usar tarefas de base, período único e múltiplo, Doença + Mãos, CNAE, UF, limpeza da seleção e contexto sem dados. Para medir paridade de performance, montar uma bateria com uma mesma métrica e uma mesma interação observável. Reportar também os fluxos completos dos dashboards reais, com a carga e a quantidade de visuais de cada um. Manter resultados das duas baterias identificáveis e registrar falhas e valores atípicos.

Versionar somente registros agregados e descrições reproduzíveis. Para portfólio e LinkedIn, usar gráficos com unidade, número de execuções, contexto e condições, além de capturas próprias revisadas. Explicitar onde os resultados dependem do caso de uso e onde a comparação tem limites. A decisão editorial e a autorização de publicação pertencem à Fase 8.
