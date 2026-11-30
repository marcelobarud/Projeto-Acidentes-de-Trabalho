# Fase 3.1.1 — Materialização dimensional e desempenho

O Python passou a entregar a fato e nove dimensões prontas. O Desktop carregou as onze tabelas, incluindo o calendário em M, e reproduziu as contagens após salvar, fechar, reabrir e atualizar novamente. A composição provisória B mantém a unidade **Registros de CAT**, as repetições residuais e os dois papéis de data. A prova de conceito original e as referências de design foram preservadas.

## Auditoria e implementação

No PBIP do commit `2a00bc2`, `FonteCAT` selecionava sete CSVs planos de 18 colunas, conferia contagens e recurso por lote, tipava, combinava e construía chaves. A fato projetava 12 campos. As nove dimensões derivadas selecionavam colunas, removiam duplicidades e acrescentavam rótulos ou atributos. O calendário varria datas de ocorrência e emissão. A carga de referência mostrou consultas diferentes lendo os mesmos CSVs simultaneamente. A expressão intermediária, por si só, não assegurava o reaproveitamento das leituras.

O Python valida a entrada plana e materializa uma linha da fato para cada linha de origem, com chaves dimensionais e validação referencial. O Power Query seleciona o snapshot pelo caminho fixado, confere manifesto e cabeçalho e importa um CSV por tabela. As consultas não recompõem dimensões nem leem a fato para localizar datas. A chave inteira anatômica reduz o texto repetido. As demais dimensões mantêm a chave natural textual. O calendário usa os limites no manifesto e produz datas contínuas no ano completo. O modelo preserva as onze relações unidirecionais. O filtro inicial PBIR passou a usar literais textuais compatíveis com o Desktop. [Diagrama e atualização](../../arquitetura/modelo-dimensional-cat-2026.md) · [Contrato, cardinalidades e geração de chaves](../../arquitetura/contrato-dimensional-cat-2026.md)

## Reconciliação e homologação

| Recorte | Registros de CAT | Elegíveis | Fora da silhueta |
|---|---:|---:|---:|
| Integral B | 624.852 | 525.070 | 99.782 |
| Ocorrência jan–set/2026 | 624.843 | 525.062 | 99.781 |
| Ocorrência em outubro/2026 | 9 | 8 | 1 |
| Emissão jan–set/2026 | 624.653 | — | — |

O teste DAX usou `DATESBETWEEN` no calendário para ocorrência e `USERELATIONSHIP` para emissão. Os filtros isolados confirmaram Mãos (174.701), CNAE 8610 (56.402), CBO 322205 (39.898), sexo Feminino (225.233) e CNAE ausente (21.897). A revisão independente comparou os 624.852 pares de linhas com a origem e conferiu cada dimensão pela respectiva chave, os 42 hashes anatômicos, os CSVs e a igualdade dos manifestos. O marcador CBO 000000 permanece distinto e ocorre seis vezes na origem.

O Desktop exibiu o filtro inicial de ocorrência na página antes e depois da reabertura, e o PBIR fixa os nove meses de janeiro a setembro. As duas cargas do novo PBIP terminaram sem erro e a consulta de reconciliação reproduziu os resultados. A consulta auxiliar confirmou 365 datas, seis ocorrências do marcador CBO, 624.852 no total absoluto mesmo com outubro selecionado, nove no contexto de outubro e zero elegíveis sob seleção exclusivamente não elegível. A suíte executou 78 testes, com 77 aprovados e um ignorado por exigir links simbólicos no Windows. Os cinco novos testes cobrem cenário sintético, escrita e reativação, estabilidade, colisão, multiplicidades, chave órfã, esquema e arquivo adicional. A revisão identificou e permitiu corrigir o filtro de página e preservar o rótulo do CBO.

## Benchmark local

Medições em Windows, oito processadores lógicos e 17,04 GB de memória física. Foram usadas cópias de teste com a mesma composição B. Os intervalos de atualização refletem observações da interface durante a execução e na primeira verificação após o término. A carga de referência abriu com dados disponíveis e foi atualizada manualmente. A primeira carga dimensional partiu de uma cópia sem cache, seguida da atualização após reabertura. Houve processos de Desktop e tarefas Python concorrentes em parte das medições. As diferenças observadas são locais, sem controle completo de cache e sem significância estatística.

| Medida | Arquitetura plana | Arquitetura dimensional | Variação observada |
|---|---:|---:|---|
| CSVs consumidos pelo Desktop | 130.402.585 bytes | 80.948.898 bytes | −49.453.687 bytes (−37,9%) |
| CLI Python com publicação pronta | 15,066 s para validar o plano | 2,963 s para validar o dimensional pronto, além da etapa plana quando executada | Custo adicional da validação dimensional de 2,963 s |
| Pico de working set Python, amostragem a cada 100 ms | 23.203.840 bytes na reexecução | 24.121.344 bytes na reexecução. 25.587.712 bytes na primeira materialização | Pipelines distintos, valores por processo |
| Primeira materialização dimensional v2 | — | 44,644 s incluindo validação e escrita, com carga anterior concorrente | Custo inicial observado antes do reaproveitamento local das chaves calculadas |
| Geração isolada dos dez CSVs, com reaproveitamento das chaves | — | 8,137 s | 624.852 linhas e os mesmos 80.948.898 bytes, sem validação e ativação |
| Atualização Desktop | Ainda carregava aos 103 s, concluída até 173 s | Ainda carregava aos 3 s, concluída até 29 s. Após reabrir, concluída até 28 s | Intervalos observados mais curtos no novo PBIP |
| Consulta DAX de nove linhas | 271,7 ms | 205,4 ms e 220,2 ms | Diferença de 51,5 a 66,3 ms nesta amostra |
| Abertura do projeto | Baseline sem tempo confiável | Reabertura com cache confirmada em até 40 s | Sem comparação direta |
| Memória da atualização Desktop | Pico comparável indisponível | Pelo menos 2,60 GB na soma amostrada de Desktop, Mashup e Analysis Services | Limite inferior, sujeito a páginas compartilhadas e ao erro de faixa do agregador |
| Cache de modelo salvo | Verificação separada do tamanho interno | 3.742.446 bytes em `cache.abf` | Backup local comprimido |
| Tempo total ponta a ponta | Sem cronômetro contínuo comparável | Sem cronômetro contínuo comparável | O preparo passa a ter custo próprio. A validação pronta e o refresh foram medidos separadamente |

O candidato com chave anatômica textual consumia 124.933.746 bytes de CSV. A chave inteira baixou esse volume em 43.984.848 bytes na comparação das duas materializações. Há ganho no volume entregue e no tempo observado de atualização, com custo adicional de preparar e reter o snapshot. O tamanho residente do VertiPaq permanece sem medição.

Os executores de engenharia e BI atingiram o limite de uso durante o trabalho. O orquestrador assumiu a implementação com os mesmos critérios de aceite. A revisão independente foi concluída com o perfil homologado.

## Armazenamento, versão e próxima fase

Foram inventariados 175.974.427 bytes brutos, 1.580.495.008 bytes em tratados de várias versões, 744.490.959 bytes na área temporária do pipeline e 260.810.014 bytes na área plana, incluindo 130.402.585 bytes da cópia preliminar. Mantendo ambas as versões dimensionais geradas nesta fase, o acréscimo é de 205.901.482 bytes com os manifestos. Os quatro CSVs redundantes indicados anteriormente continuam idênticos por SHA-256 e somam 194.580.114 bytes. Nenhum desses candidatos foi removido. [Auditoria e retenção](../../governanca/armazenamento-cat.md)

O manifesto da [exportação documental](../../Ultimos_Documentos.zip) identifica o commit consolidado. A composição continua provisória enquanto a consulta ao INSS estiver pendente. Na Fase 3.2, validar os dois denominadores no contexto da silhueta, testar seleções anatômicas e registrar o tratamento de categorias fora da figura e de contextos sem dados.
