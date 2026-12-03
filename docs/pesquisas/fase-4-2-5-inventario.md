# Fase 4.2.5 — Inventário de dados CAT 2026 e lacunas analíticas

**Estado:** inventário técnico local; não altera o contrato de ingestão, a seleção de arquivos, as regras de negócio nem o modelo dimensional. Valores individuais de microdados não foram reproduzidos neste documento.

## Escopo e evidências

O inventário cruza os metadados agregados já registrados em [qualidade-cat-2026.json](../dados/qualidade-cat-2026.json), [perfil-cat.md](../dados/perfil-cat.md), [matrizes-cat-2026.md](../dados/matrizes-cat-2026.md), o contrato dimensional ([contrato-dimensional-cat-2026.md](../arquitetura/contrato-dimensional-cat-2026.md)) e os manifestos locais de publicação. Os arquivos brutos e tratados permanecem em diretórios locais ignorados pelo Git; não foram copiados, reexportados nem examinados para este relatório. O manifesto local foi consultado apenas para competência, contagem, identidade/versionamento e esquema.

Os diagnósticos agregados homologados abrangem nove recursos mensais, janeiro a setembro de 2026: **830.893 linhas lidas e processadas, zero rejeitadas**. Isso descreve as linhas dos arquivos catalogados; não prova população completa, acidentes únicos ou trabalhadores únicos. O recorte processado mantém a unidade **Registros de CAT**.

## Cobertura por recurso

| Competência nominal | Linhas observadas | Presente no snapshot dimensional local ativo |
|---|---:|---|
| 2026-01 | 53.595 | Sim |
| 2026-02 | 65.622 | Sim |
| 2026-03 | 72.021 | Sim |
| 2026-04 | 74.363 | Sim |
| 2026-05 | 214.049 | Sim |
| 2026-06 | 140.513 | Não |
| 2026-07 | 65.528 | Não |
| 2026-08 | 67.583 | Sim |
| 2026-09 | 77.619 | Sim |
| **Todos os nove recursos observados** | **830.893** | — |

O ponteiro `data/analitica/cat-dimensional/manifesto.json`, no estado local inspecionado, aponta para `snapshot-cc577a9d48b9fb090f0d2e7b`, contrato `cat-dimensional-v2`, política `B-2026-v1` e sete recursos, com **624.852 linhas**. O recorte ativo contém janeiro a maio, agosto e setembro; junho e julho não constam nele. Portanto, a contagem de nove recursos não deve ser apresentada como contagem do snapshot dimensional ativo. A diferença entre os universos está explicitada, mas este inventário não muda a regra de seleção nem decide se o snapshot deveria conter os outros dois meses.

O mesmo manifesto dimensiona `FatoCAT` com 624.852 linhas e sem chave analítica de acidente/pessoa; `DimRecurso` com 7 linhas; `DimAnatomia` com 42; `DimTipoAcidente` 3; `DimCNAE` 686; `DimCBO` 2.214; `DimSexo` 4; `DimFaixaEtaria` 7; `DimNaturezaLesao` 28; e `DimAgenteCausador` 274. As dimensões têm as chaves/atributos definidos no contrato dimensional e não acrescentam campos de identificação individual.

O número elevado do recurso nominal de maio e as diferenças entre competências são observações do material publicado, não evidência de caráter cumulativo, incremental, substitutivo ou de cobertura completa. A qualidade documenta repetições exatas internas e entre arquivos. A soma de arquivos não é apropriada para estimar acidentes únicos; também não há autorização ou base metodológica para remover duplicatas. A interpretação temporal e a resposta oficial continuam pendentes, conforme a [consulta de esclarecimento ao INSS](../pesquisas/consulta-inss-cat-2026.md).

## Campos, disponibilidade e bloqueios

O leiaute recente tem 27 posições observadas, com cabeçalhos preservados e campos de mesma denominação tratados posicionalmente quando necessário. O contrato dimensional atual seleciona atributos de ocorrência/emissão e chaves para dimensões; a publicação ativa da fato tem 12 colunas, e suas dimensões conservam rótulos/códigos necessários aos recortes já autorizados. Um campo existir no bruto não implica que possa ser usado analiticamente.

| Campo ou tema | Evidência e estado para enriquecimento |
|---|---|
| Data da ocorrência e data de emissão | Disponíveis no leiaute e preservadas como papéis temporais distintos. Há registros em que a competência nominal não coincide com ocorrência ou emissão. A competência do arquivo não deve substituir essas datas. |
| Tipo de acidente, parte do corpo, natureza da lesão, agente causador | Categorias publicadas e mantidas no contrato. A classificação anatômica é conservadora; categorias ambíguas/amplas, múltiplas e sem localização não são forçadas a uma região. |
| CNAE e CBO | Códigos e rótulos textuais disponíveis, inclusive categorias ausentes/marcadoras. A forma observada não comprova validade na versão oficial da classificação. Mapeamentos hierárquicos oficiais não estão incorporados às dimensões atuais. |
| CID-10 | Bloqueado para análise: a qualidade documenta ausência de conteúdo útil nos recursos de agosto e setembro de 2026; a aplicação e a cobertura do campo ao longo das demais competências ainda precisam de avaliação compatível e documentação oficial. Não usar o campo para diagnóstico ou enriquecimento até confirmar disponibilidade, versão e semântica. |
| UF de ocorrência | Bloqueada para análise geográfica por anomalias de domínio/consistência documentadas. Não inferir correção pelo nome da UF nem derivar município de ocorrência. |
| Município e UF do empregador | Referência cadastral do empregador/sede conforme glossário disponível; não representam automaticamente local de ocorrência nem residência. Código–nome e semântica devem ser validados antes de recortes territoriais. |
| Identificador do empregador | Não exportado para o modelo nem contado por valor; pode conter identificadores pessoais. Não usar como chave de pessoa, acidente, exposição ou empresa pública sem uma avaliação de proteção, finalidade e semântica. |
| Data de nascimento | Valor individual é restrito ao tratamento em memória; a saída autorizada é faixa etária derivada na ocorrência, sem a data exata. Ausências e marcadores devem continuar refletidos na cobertura. |
| Sexo | Categoria declarada, incluindo estados de ausência/indeterminação; não inferir sexo a partir de nascimento ou outra característica. |
| Data de afastamento e despacho | Datas administrativas/previdenciárias, com ausências e marcadores. A data de afastamento isolada não mede duração, retorno ou dias perdidos. |
| Município de ocorrência | Não existe campo confirmado no leiaute CAT observado. `Munic Empr` não pode substituí-lo. |
| Lateralidade | Não existe campo de lateralidade no leiaute CAT observado. Não derivar lado esquerdo/direito de rótulo anatômico nem separar lados como registros. |
| Chave de acidente/trabalhador/CAT única | Não foi identificado identificador público validado para ligar comunicações ao mesmo acidente ou trabalhador. Emitente/tipo de acidente não substituem tal chave. |

As limitações por competência incluem campos de nascimento/sexo com padrões de preenchimento distintos nos recursos recentes, o CID sem conteúdo útil em agosto/setembro e geografia de ocorrência bloqueada. Os perfis agregados descrevem completude e anomalias sem expor datas de nascimento, identificadores ou cruzamentos de baixa contagem. O limiar de divulgação registrado no perfil é 20 para as células de qualidade; resultados novos devem manter o mecanismo de supressão correspondente e evitar combinações raras que permitam reidentificação.

## Decisões aplicáveis sem mudança de arquitetura

- Preservar procedência por recurso, competência nominal, hash/versão e contagem recebida; tratar mudança de conteúdo como nova versão observável, não como atualização silenciosa.
- Manter registros de CAT como unidade e preservar multiplicidade. Sinalizar repetições em diagnósticos agregados; não deduplicar por coincidência de atributos.
- Preservar os campos e rótulos de origem e versionar qualquer tabela oficial de correspondência. Não substituir categorias desconhecidas ou genéricas por uma classificação presumida.
- Manter `data_acidente` e `data_emissao_cat` separados. Declarar explicitamente a data e o universo em cada comparação externa.
- Manter dados brutos, campos pessoais, caches e valores raros fora do Git e de saídas públicas; compartilhar apenas estatísticas agregadas com proteção contra divulgação.
- Não adicionar CID-10, geografia de ocorrência, lateralidade, município de ocorrência, duração do afastamento nem identificadores como dimensões até que fonte, definição, versão, cobertura, finalidade e qualidade sejam documentadas e aprovadas.

## Diagnósticos reproduzíveis já existentes

Não foi criado script paralelo: a auditoria agregada existente e os testes de ingestão, auditoria temporal, campos e anatomia já são a superfície de reprodução estabelecida (`scripts/auditar_cat_2026.py`, `scripts/cat/auditoria_*.py` e `tests/test_cat_auditoria_*.py`). A execução deve apontar para os dados locais existentes e manter saídas agregadas; não se deve salvar amostras de linhas. Este inventário é leitura de metadados e relatórios existentes, não uma nova execução integral das auditorias.

## Lacunas para pesquisa e recomendação

1. Resolver a cobertura e a seleção dos recursos, inclusive a ausência de junho/julho no snapshot ativo, a interpretação da competência nominal e a evolução de maio–julho, com a resposta do INSS ou documentação versionada.
2. Obter a versão aplicável do dicionário de CAT e referências oficiais versionadas para CBO, CNAE, natureza, agente e demais domínios autorizados; guardar a procedência e os rótulos da fonte.
3. Reavaliar CID-10 somente com evidência por competência sobre preenchimento, significado e versão. Até lá, mantê-lo bloqueado.
4. Manter UF de ocorrência e qualquer estimativa territorial bloqueadas até esclarecer as anomalias; não confundir localização do empregador com local do acidente.
5. Formular eventuais cruzamentos com fontes externas apenas após validar população, unidade, período, geografia, cobertura e denominadores. Contagens de CAT não são automaticamente acidentes ou pessoas únicos.
6. Registrar as evidências, limites e decisão de cada campo antes de alterar contrato, transformações, dimensões ou medidas. Qualquer mudança requer nova autorização de escopo.

**Recomendação ao orquestrador:** usar este inventário como linha de base para pesquisa de fontes e cobertura; solicitar/avaliar documentação oficial pendente antes de enriquecer o esquema. Nenhuma mudança de pipeline, modelo semântico ou PBIP é proposta neste artefato.
