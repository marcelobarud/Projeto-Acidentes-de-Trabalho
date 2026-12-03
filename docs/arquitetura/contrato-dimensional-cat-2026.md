# Contrato dimensional da CAT 2026

O Python compõe o cenário B, prepara a estrela, constrói e valida as chaves e publica o conjunto. O Power Query seleciona o snapshot e importa os CSVs com cabeçalho e tipos explícitos. O modelo gerencia cardinalidade, propagação de filtros, organização e compressão. DAX calcula medidas dependentes do contexto. A camada visual cuida da apresentação, navegação e interação.

## Publicação e recuperação

`python scripts/publicar_cat_dimensional.py` lê a publicação plana ativa, prepara um diretório temporário ao lado do destino, valida o conjunto e o renomeia para um snapshot imutável. Só então substitui atomicamente `data/analitica/cat-dimensional/manifesto.json`. Caso a troca falhe após a conclusão do snapshot, a reexecução valida e pode ativar a versão já pronta. O lock do pipeline serializa publicação plana e dimensional. Os manifestos da pasta e do ponteiro têm o mesmo conteúdo.

O contrato ativo `cat-dimensional-v2` registra a política B, identidade e hash do manifesto de origem, versão das regras, recursos oficiais, contagens, limites de ocorrência e emissão e metadados de esquema, bytes, linhas e SHA-256 dos dez CSVs. A convenção é UTF-8, separador ponto e vírgula e datas ISO. O caminho configurado no PBIP é o snapshot informado pelo CLI. Como cada consulta pode ser avaliada separadamente, ela referencia a mesma pasta já fixada no parâmetro. Uma troca do ponteiro externo só é aplicada quando o parâmetro é atualizado.

A publicação plana continua reproduzível a partir do tratado integral. O Power BI depende somente da versão dimensional selecionada. O ordinal de origem fica na engenharia, com ordem de materialização correspondente aos arquivos e linhas de entrada. Não há agregação nem deduplicação da fato.

## Tabelas e chaves

| Tabela | Grão e chave primária | Atributos e tratamento de ausência | Linhas × campos |
|---|---|---|---:|
| FatoCAT | Um registro de CAT. Sem PK analítica | Datas de ocorrência e emissão, óbito e nove FKs. A multiplicidade de linhas é preservada. | 624.852 × 12 |
| DimAnatomia | Uma combinação de atributos anatômicos. Chave substituta inteira | Rótulo de origem, grupo, sub-região, status, elegibilidade e categoria de exclusão. Ordenação por grupo. | 42 × 8 |
| DimTipoAcidente | Uma categoria publicada | Rótulo e valor de origem. | 3 × 3 |
| DimCNAE | Um código publicado ou ausência | Código textual, rótulo e situação. | 686 × 4 |
| DimCBO | Um código publicado, ausência ou marcador | Código textual, rótulo e situação. O marcador 000000 tem identidade própria. | 2.214 × 4 |
| DimSexo | Uma categoria de sexo | Categoria original e rótulo. | 4 × 3 |
| DimFaixaEtaria | Uma categoria etária | Faixa na ocorrência e rótulo. | 7 × 3 |
| DimNaturezaLesao | Uma categoria de natureza da lesão | Categoria original e rótulo. | 28 × 3 |
| DimAgenteCausador | Uma categoria de agente | Categoria original e rótulo. | 274 × 3 |
| DimRecurso | Um CSV plano selecionado, pelo nome | Recurso, competência, hash e total do extrato desse lote. | 7 × 5 |
| DimCalendario | Uma data contínua, gerada em M | Ano, trimestre, mês, número do mês e ano-mês. Ocorrência ativa e emissão inativa. | 365 × 6 |

As dimensões simples mantêm as chaves naturais textuais e o marcador reservado `§AUSENTE§` para valores em branco. O código 000000 do CBO continua distinto. As dimensões de códigos não incluem hierarquias oficiais sem uma referência validada. Chaves textuais duplicadas por variação de caixa e referências órfãs bloqueiam a publicação.

Na anatomia, a chave é o inteiro sem sinal obtido dos quatro primeiros bytes do SHA-256 da lista JSON dos cinco atributos de identidade, serializada em UTF-8. A mesma combinação gera a mesma chave em outras publicações. A materialização rejeita colisões entre combinações diferentes antes da troca do ponteiro. O tipo Int64 no Power BI comporta todo o domínio. A comparação de duas materializações mediu a economia do inteiro no CSV. O tamanho interno do VertiPaq é uma medição separada.

As datas mínimas e máximas observadas foram **1º de janeiro a 1º de outubro de 2026**, tanto para ocorrência quanto para emissão. O calendário abrange os anos completos desse intervalo e é gerado sem leitura adicional da fato. O modelo mantém relações unidirecionais das dimensões para a fato. [Diagrama e atualização](modelo-dimensional-cat-2026.md)


## Integração v3 — contrato enriquecido

O publicador v3 gera snapshots imutáveis sem trocar o ponteiro v2. A versão integrada acrescenta somente `uf_empregador_key` à fato; a posição de origem existe somente na auditoria local e não é importada para o modelo. DimUFEmpregador tem 29 linhas e relação unidirecional com a fato. CBO/CNAE recebem atributos de referência mantendo códigos e rótulos originais, estados e metadados da correspondência. UF e região são cadastrais do empregador, não localização de ocorrência; município não foi integrado.

O PBIP possui ramos explícitos para os contratos v2 e v3. Com v2, lê as colunas antigas de CBO/CNAE, preenche os atributos novos com valores vazios, cria chave UF nula na fato e uma DimUFEmpregador vazia. Assim, a inspeção estrutural indica compatibilidade do modelo atual com v2 sem substituir a estrutura semântica; a confirmação por atualização deve ser feita em cópia técnica isolada e não no relatório principal aprovado. A configuração local seleciona snapshot por nome e valida o manifesto/arquivos. Snapshots v2, v3 e ponteiro anterior são preservados.

A integração v3 no PBIP principal foi aprovada manualmente pelo usuário: filtros funcionando e nenhuma perda de funcionalidades anteriores reportada. A aprovação geral não confirma cenários individuais de cada atributo e interação. As fontes oficiais e seus hashes são descritos em [referências da fase](../pesquisas/fase-4-2-5-referencias.md) e os arquivos brutos permanecem em cache local ignorado. Vigência histórica CBO, termos de redistribuição e validade semântica CNAE seguem ressalvas.
