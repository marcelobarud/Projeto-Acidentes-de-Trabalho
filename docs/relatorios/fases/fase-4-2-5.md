# Fase 4.2.5 — checkpoint de pesquisa de fontes

**Estado:** checkpoint de pesquisa; integração e conclusão integral dependem de aprovação posterior. Não foram alterados pipeline produtivo, snapshot, PBIP ou modelo semântico.

## Evidências

O [inventário de campos](../../pesquisas/fase-4-2-5-inventario.md) reúne informações presentes e restrições. O snapshot B contém 624.852 registros e sete recursos; nove recursos brutos de janeiro a setembro foram examinados nas auditorias anteriores. São registros de CAT, não acidentes ou pessoas únicas. CID-10 sem conteúdo útil nos recortes avaliados e UF de ocorrência anômala permanecem bloqueados; localização do empregador é cadastral e não substitui a ocorrência.

A [pesquisa CBO/CNAE](../../pesquisas/fase-4-2-5-ocupacoes.md) testou referências oficiais no snapshot: CBO com cobertura de registros superior a 99,8% (contagens suprimidas para proteção de células pequenas); CNAE, 660 de 685 códigos informados e 602.633 registros com correspondência unívoca por prefixo de classe. A CNAE não permite atribuir subclasse por essa chave. A vigência e o universo do CSV CBO, códigos residuais e semântica da conversão CNAE exigem avaliação antes de integração. Os testes por competência nominal e o script exploratório reproduzível foram documentados, com supressão de células pequenas. Exemplos: CBO 322205, Técnico de enfermagem; CNAE 8610 corresponde à classe 86101, Atividades de atendimento hospitalar.

As [fontes oficiais e complementares](../../pesquisas/fase-4-2-5-fontes.md) abordam eSocial, geografia, CID, RAIS, Caged, AEAT, AEPS e outras. Tabelas de vocabulário eSocial não provam correspondência com os rótulos da CAT; bases agregadas têm populações e períodos próprios. Não produzir taxas antes de compatibilizar denominadores e populações.

## Matriz inicial

| Oportunidade | Estado | Condição para avanço |
|---|---|---|
| Descrições CBO | Viável com ressalvas | Confirmar edição/vigência, resíduos, termos e rastreabilidade; preservar códigos. |
| Descrições CNAE | Viável com ressalvas | Confirmar origem da chave, resíduos, descrição de classe e não inferir subclasse. |
| Geografia do empregador | Viável com ressalvas | Confirmar chaves territoriais, qualidade e semântica cadastral. |
| UF da ocorrência | Dependente de esclarecimento oficial | Investigar domínio e inconsistências; não substituir por UF do empregador. |
| CID-10 | Inviável nos recortes examinados | Não reconstruir diagnóstico ausente; verificar outras competências antes de generalizar. |
| Agente/natureza/corpo e eSocial | Dependente de evidência | Comprovar compatibilidade antes de elaborar equivalência. |
| RAIS, Caged, AEAT/AEPS | Possibilidade futura | Comprovar população, exposição, período, geografia e termos antes de integrar ou calcular taxas. |

## Arquitetura proposta e lacunas

Se aprovadas, materializar referências versionadas em dimensões Python, guardando chave e rótulo originais, edição, data, hash e estado de correspondência; importar e tipar no Power Query. Não repetir descrições na fato nem alterar relações ou medidas nesta etapa. Análises futuras podem explorar ocupação e classe econômica, após testes de compatibilidade, sem inferir exposição.

Cobertura por competência, duplicidades e armazenamento devem ser demonstrados onde não constarem das pesquisas; licenças e termos precisam ser confirmados por recurso. Não afirmar cobertura de classificações não comparadas nem aceitar correlação textual como equivalência oficial. Resultados de pesquisa, não autorização para integração.

## Validação e armazenamento

A estimativa exploratória de títulos CBO na dimensão em CSV é acréscimo de 72.822 bytes; não estima compressão VertiPaq nem PBIX. Para CNAE, estimativa depende da decisão sobre a chave. O script exploratório exige supressão mínima de 20; não exibe células individuais pequenas. A revisão independente indicou correções de supressão complementar e da fronteira de arredondamento, aplicadas ao script. Testes: seis de auditoria de campos e 19 do exportador aprovados; compilação do script passou. Fontes e resultados são apenas checkpoint, sujeitos à aprovação e aos termos de cada referência.


## Checkpoint de enriquecimento candidato

O [candidato dimensional isolado](../../pesquisas/fase-4-2-5-candidato.md) não é uma publicação do contrato de produção e não foi promovido. A fato e outras dimensões permanecem byte idênticas; 624.852 registros, zero órfãos e nove dimensões com chaves únicas. Em janeiro–setembro: 624.843 = 525.062 elegíveis + 99.781 fora. A segunda execução levou 8,158 s e o diretório total ocupou 81.788.778 bytes. CBO preserva os atributos originais e acrescenta hierarquia; CNAE acrescenta seção, divisão, grupo e classe, sem inferir subclasse. Não houve atualização ou integração no Power BI.

A [referência CBO](../../pesquisas/fase-4-2-5-cbo.md) contém hierarquia validada por prefixos; sua vigência histórica e termos explícitos de redistribuição não foram confirmados. A [auditoria CNAE](../../pesquisas/fase-4-2-5-cnae.md) encontrou que a transformação local valida quatro dígitos e não documenta remoção do verificador; a correspondência pelo prefixo oficial é estrutural e não comprova semântica da origem. O manifesto candidato registra hashes das entradas derivadas, mas não vincula automaticamente os hashes dos recursos oficiais brutos: referências estão temporárias, não versionadas para produção. Resolver proveniência, termos e materialização reproduzível antes de promoção.

A [investigação geográfica](../../pesquisas/fase-4-2-5-geografia.md) analisou nove recursos no grão de linhas de arquivos e observou divergências sistemáticas entre UFs; coerência do prefixo municipal não prova município completo nem local do acidente. A [pesquisa de agentes e natureza](../../pesquisas/fase-4-2-5-agentes-natureza.md) preserva rótulos e não atribui códigos eSocial por semelhança. Ambas requerem decisão específica antes de integração.

A revisão independente identificou riscos de gravação sobre snapshot, de supressão de células e de proveniência. As saídas CBO/CNAE agora usam criação exclusiva e recusam destino em dados ativos; células pequenas e complementares foram suprimidas nas evidências. Revisão estrutural não substitui execução no Power BI nem validação de licença e vigência. Gitleaks e testes aplicáveis são executados no encerramento do checkpoint; a fase permanece aberta até decisão do usuário.
