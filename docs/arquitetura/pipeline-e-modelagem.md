# Proposta preliminar de pipeline e modelagem

A ingestão, o tratamento e a reconciliação do layout piloto foram implementados na Fase 2.2. Este documento preserva a proposta de modelagem. [Pipeline local](pipeline-cat-piloto.md) · [Contrato de dados](../dados/contrato-cat-piloto.md)

A Fase 2.3.2 delimita a primeira versão do dashboard a ocorrências de 2026. A [proposta de contrato de consumo](contrato-consumo-cat-2026.md) registra os campos previstos, os denominadores anatômicos e os controles da futura publicação analítica.

**Data:** 29/11/2026. **Estado:** recomendada para revisão. A proposta usa o [perfil CAT](../dados/perfil-cat.md) e a [auditoria do protótipo](../relatorios/fases/auditoria-tecnica.md).

## Arquitetura

| Camada | Proposta e justificativa |
|---|---|
| Descoberta | Python consulta o catálogo oficial CKAN pelo ID do conjunto, registra IDs dos recursos e examina rótulo, descrição e competência. O slug pode mudar e o arquivo de uma competência pode conter múltiplos meses de ocorrência. |
| Bruto | Guardar os ZIPs originais em área local fora do Git. Calcular SHA-256 antes de abrir, registrar tamanho e extrair somente o CSV esperado de cada lote. O CSV é preferível nas amostras porque permite preservar colunas homônimas por posição. O JSON oficial também apresenta chaves repetidas. |
| Manifesto | Guardar conjunto, recurso, competência nominal, URL, horário da coleta com fuso, status HTTP, tamanho, hash do ZIP e do membro, ETag ou Last-Modified se presentes, nome e formato do membro, versão de layout, versão do parser, número de linhas, resultado e localização local. Tratar correção como nova versão do mesmo recurso se o conteúdo mudar. |
| Tratamento | Identificar versões pela lista ordenada de cabeçalhos, incluindo repetições. Ler em CP1252 apenas para os layouts verificados e declarar delimitador e terminadores. Renomear campos homônimos de forma reversível e documentada. Manter códigos como texto, analisar datas explicitamente, separar sentinelas e produzir apenas atributos necessários ao painel. |
| Intercâmbio | Começar com CSV UTF-8 tabular por recurso ou competência, com protocolo de publicação e colunas de proveniência. Acrescentar tipos no Power Query e manter partições de esquema compatível na mesma pasta. JSON pode servir ao manifesto e aos relatórios de qualidade. |
| Camada semântica | Power BI Import com PBIP versionado e Deneb para o mapa corporal. Manter o agregado oficial e a CAT em fatos distintos, com medidas e nomes específicos. Testar o conector Pasta e o refresh em uma janela piloto antes de ampliar a ingestão. |

**Dimensão do problema.** Os CSVs de maio/2023 e agosto/2026 têm aproximadamente 33,64 e 30,95 MB decimais e 57.499 e 67.583 linhas. Uma extrapolação de doze lotes análogos sugere **690 mil a 811 mil linhas e 371 a 404 MB de CSV por ano**, ou **177 a 193 MB/ano em ZIP** com múltiplas representações. Em cinco anos, a ordem de grandeza seria **3,45 a 4,05 milhões de linhas** e **1,86 a 2,02 GB de CSV bruto**. Dezembro/2025, com 126 linhas, fica fora da extrapolação. São ordens de grandeza para planejar o piloto, sem estimar a cobertura do catálogo ou o tamanho em memória no Power BI.

**Escalonamento.** Medir tempo de leitura, cardinalidade e tempo de atualização antes de escolher Parquet. Considerá-lo quando tipos e compressão forem úteis e o conector de destino for adequado. Um banco de dados se justifica se a carga e os consumidores exigirem consulta concorrente, acesso governado ou atualização seletiva com serviço compartilhado. Por ora, Python, CSV, PBIP e Deneb atendem à prova de conceito.

## Regras para uma carga piloto

1. Registrar conteúdo por recurso e hash. Uma execução repetida sobre o mesmo conteúdo deve produzir o mesmo perfil e a mesma saída tratada. A chegada de uma versão diferente exige comparar schema, quantidade e distribuição por data, além de registrar a versão substituída.
2. Processar originais como somente leitura. Validar layout antes da publicação. Colunas acrescentadas, removidas, duplicadas ou reordenadas devem gerar alerta com contexto. Arquivo truncado, erro de decodificação ou tipo desconhecido bloqueia a publicação da partição afetada.
3. Manter resultados separados para qualidade de formato, preenchimento e comparabilidade. Um arquivo válido pode ter conteúdo parcial ou distribuição atípica, como em dezembro/2025. Exibir a condição e a versão na cobertura temporal do painel. Reconciliar `lidas = emitidas + rejeitadas` por arquivo e publicar a saída validada em uma única troca.
4. Definir logs com recurso, versão, status, duração, contagens antes e depois, motivos de descarte técnico e distribuição de nulos. O log público contém agregados e nunca valores de campos pessoais ou linhas de erro.
5. Testar offline com casos sintéticos de cabeçalhos repetidos, sentinelas, datas inválidas, arquivo republicado e preservação de zeros à esquerda. Manter checksums e manifestos locais. Só versionar regras, testes e a documentação, além de pequenos arquivos agregados com condições de uso verificadas.

## Granularidade e chaves

**Fato Registros CAT.** Uma linha por linha válida do CSV de uma versão de recurso. A chave técnica **ID do recurso + hash da versão + ordinal da linha** garante rastreabilidade e reexecução. O ordinal identifica a linha do arquivo. Os arquivos amostrados não sustentam chave de trabalhador, de acidente ou de ligação entre emissão inicial, reabertura, retificação e comunicação de óbito. Registros iguais em valores observáveis continuam na contagem até haver regra comprovada. Um derivado analítico pode conservar competência, versão e grupo anatômico sem expor os atributos individuais originais.

**Fato AEAT/AEPS.** Uma linha do corte agregado com sua própria edição, período, universo, situação de CAT, motivo e chaves dimensionais disponibilizadas na tabela. Manter “com CAT” e “sem CAT” explicitamente. Evitar empilhar cortes sobrepostos da mesma publicação como se fossem eventos disjuntos.

| Dimensão proposta | Relacionamento e condição de adoção |
|---|---|
| Data da ocorrência e da emissão | Para o piloto, usar duas dimensões com papéis explícitos e relacionamento ativo 1:* cada, quando os campos estiverem confirmados. Uma única dimensão com ocorrência ativa e emissão inativa via `USERELATIONSHIP` é suficiente se o usuário precisar trocar o eixo apenas em medidas específicas. Competência do arquivo continua como atributo de proveniência distinto. Registrar também data de despacho, quando útil, com semântica previdenciária. |
| Parte do corpo | 1:* por correspondência versionada, com descrição original e hierarquia região → sub-região. A geometria consome a chave de região. Status separados para não informado, genérico, sem correspondência e layout sem campo. O relatório atual segue com o mapa original. [Dicionário preliminar](../dados/dicionario-anatomico.md) |
| CNAE e CBO | 1:* por códigos textuais normalizados, preservando os valores originais e a edição da classificação. Priorizar níveis agregados após medir completude e consistência código–descrição. CNAE é do empregador; CBO precisa corresponder à ocupação registrada. |
| Localidade | Dimensões por papel se confirmadas. Município do empregador e UF da ocorrência são conceitos diferentes. Suspender a geografia da ocorrência até esclarecer o domínio e a possível troca de rótulos encontrada na amostra. Evitar derivar município do acidente ou residência da coluna de empregador. |
| Tipo de acidente | 1:* por classificação típica, de trajeto, doença do trabalho e desconhecido. Campo distinto de tipo de comunicação, cuja identificação permanece em investigação. |
| Natureza da lesão e agente causador | 1:* por código quando confirmado ou por domínio de rótulos versionado. Criar uma hierarquia somente onde houver classificação verificável. |

Dimensões filtram as tabelas fato em uma direção. Reservar chaves distintas para situação não informada e valor não mapeado. Medidas para CAT contam linhas válidas. Medidas de distribuição usam o total do mesmo universo e preservam o recorte de ano, motivo e demais filtros acordados. As dimensões compartilhadas entre fontes precisam de testes de domínio e granularidade antes de serem ligadas ao mesmo painel.

## Inventário de análises

| Pergunta e abordagem | Fonte e campos | Indicador | Viabilidade, prioridade e limite |
|---|---|---|---|
| Como o volume muda por mês de ocorrência? | CAT · data de ocorrência, emissão e competência | Registros por mês; atraso ocorrência→emissão | Alta após cobertura e datas verificadas. **P1.** Mostrar maturação e cobertura de emissão. |
| Quais partes são mais atingidas? | CAT · descrição anatômica; AEPS · parte, motivo; eSocial · Tabela 13 | Contagem, proporção e percentual sem mapeamento | Alta no AEPS e preliminar na CAT. **P1.** Manter agrupamento genérico separado. |
| Acidentes típicos e de trajeto têm perfis diferentes? | CAT e anuários · motivo e parte | Distribuição por motivo e cruzamento com região | Alta em agregados, condicionada a domínio CAT. **P1.** Tipo de acidente é diferente de tipo de comunicação. |
| Quais setores e ocupações concentram registros? | CAT · CNAE do empregador, CBO | Contagem, participação e completude | Média. **P1.** Ranking absoluto reflete simultaneamente tamanho, composição e registro. |
| Quais agentes e lesões se concentram em determinadas partes? | CAT · agente, natureza da lesão, parte, motivo | Tabela de contagem e participação no mesmo recorte | Média. **P1.** Normalizar nomenclaturas, monitorar máscaras e reduzir cruzamentos muito esparsos. |
| Onde se concentram os registros? | CAT · município do empregador; UF de ocorrência quando validada | Registros por unidade geográfica e cobertura | Parcial. **P2.** Papel geográfico explícito e validação do domínio são pré-condições. |
| Qual o perfil por sexo e idade? | CAT · sexo, nascimento e ocorrência; PNS em painel independente | Distribuição por faixa e proporção com idade válida | Média. **P2.** Derivar idade na ocorrência no tratamento, exportar faixa. Avaliar sentinelas, ausências e pesos na análise amostral. |
| Quais registros indicam óbito ou afastamento? | CAT · indicação de óbito e data de afastamento; SIM · óbitos como outra fonte | Registros com indicação de óbito; proporção preenchida; registros com data válida de afastamento | Média. **P2.** Uma indicação de óbito em linha é diferente de óbito único. Uma data de afastamento não mede sua duração. |
| Há sazonalidade ou concentração da emissão? | CAT · ocorrência, emissão e competência com série suficientemente longa | Registros mensais e distribuição de atrasos por estação ou mês | Condicional. **P2.** Uma série parcial ou um único ano segmentado por competência não permite inferir sazonalidade robusta. |
| Como o nível de exposição muda a leitura por setor? | AEAT · acidentes e número médio de vínculos compatíveis no mesmo CNAE, ano e território | Incidência oficial por mil vínculos | Viável como indicador oficial separado. **P3.** Para calcular a própria taxa, comprovar mesma cobertura de população, exposição e geografia. Estoque RAIS em 31/12 e total de vínculos de todos os regimes não devem ser usados como substitutos automáticos. [Exemplo de indicador do AEAT](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/AEAT-2024/subsecao_a_acidentes_do_trabalho/capitulo-59-brasil/59-2-indicadores-de-acidentes-do-trabalho-segundo-a-classificacao-nacional-de-atividades-economicas-cnae-brasil-2019) |
| O perfil previdenciário diverge das notificações de saúde? | AEAT/AEPS, CAT, SINAN, SIM, PNS ou benefícios · campos harmonizáveis | Totais e distribuições em painéis por fonte | Condicional. **P3.** Comparar definições e populações. Somar registros de fontes distintas pode contar o mesmo evento mais de uma vez. |

## Aprovações para a próxima fase

Definir recorte temporal e os campos do piloto, aprovar o dicionário anatômico após resolver os casos ambíguos e escolher o destino dos brutos fora do Git. Adoção de taxa própria, publicação de recortes geográficos de ocorrência e deduplicação por evento dependem de evidências adicionais. O próximo incremento sugerido é um piloto reexecutável sobre recursos selecionados, com contrato de dados e comparações agregadas, antes de alterar o modelo PBIP.
