# Fase 4.2.5 — enriquecimento dimensional e pesquisa de fontes

**Estado:** integração v3 homologada manualmente pelo usuário no PBIP principal; encerramento técnico sujeito às verificações finais registradas abaixo. Não implica aprovação das fontes para redistribuição nem início da Fase 4.3.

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

A revisão independente daquele checkpoint identificou riscos de gravação sobre snapshot, de supressão de células e de proveniência. As saídas CBO/CNAE agora usam criação exclusiva e recusam destino em dados ativos; células pequenas e complementares foram suprimidas nas evidências. Revisão estrutural não substituiu execução no Power BI nem validação de licença e vigência. O estado aberto descrito neste parágrafo é o estado histórico do checkpoint de pesquisa, anterior à integração v3 e à homologação manual descritas adiante.


## Integração dimensional — em preparação (03/12/2026)

O publicador v3 isolado valida e vincula referências CBO e CNAE armazenadas localmente em `data/referencias-oficiais/`, protegidas por `.gitignore`; o ponteiro v2 permanece inalterado. A revisão independente identificou riscos de identidade e revalidação, corrigidos incluindo a versão das regras na identidade e comparando com o snapshot v2. O v3 ainda exige integração coordenada de Power Query, modelo, visuais e configurador; não foi homologado no Desktop nem promovido. A vigência e redistribuição CBO e a equivalência semântica CNAE continuam ressalvas.

O [diagnóstico geográfico B](../../pesquisas/fase-4-2-5-geografia-integracao.md) avalia UF e município do empregador e preserva bloqueio da UF de ocorrência; supressão complementar protege células pequenas. A integração geográfica, homologação manual, commit e exportação estão pendentes. O usuário realizará a maior parte dos testes visuais e interativos.


## Integração v3 unificada — em validação (03/12/2026)

Foi gerado snapshot v3 isolado `snapshot-v3-e1149bf47c195f5c515ab2fb`, sem promoção do ponteiro v2. FatoCAT preserva os 12 atributos anteriores e acrescenta apenas `uf_empregador_key`; 624.852 linhas e 29 membros de UF, com 602.412 correspondências e 22.440 ausências. A verificação de P20 releu os 18 campos da projeção plana a partir dos brutos usando os mesmos auxiliares de transformação; isso verifica consistência com a implementação vigente, não uma revisão independente das regras. A auditoria por linha permanece local e fora da exportação. Município, CID-10 e UF de ocorrência não são integrados.

**Estado antes da integração no PBIP principal:** o catálogo de fontes local era persistente e ignorado, com hashes e proveniência; o conteúdo CBO não podia ser redistribuído enquanto os termos não fossem esclarecidos. A equivalência semântica CNAE e a vigência histórica CBO permaneciam ressalvas. A revisão independente encontrou e acompanhou correções de versão de regras, comparação da origem e supressão complementar. Naquele momento, a integração Power BI e o comportamento de atualização/rollback aguardavam validação; a aprovação manual posterior está registrada abaixo.


## Integração e homologação manual do v3

Em 03/12/2026, após validação estrutural e revisão da cópia de integração, o PBIP principal recebeu os campos CBO/CNAE, dimensão UF do empregador, relação e vinculações existentes dos filtros e ranking. O configurador local foi adaptado para seleção explícita e validação v2/v3; o PBIP foi configurado para `snapshot-v3-e1149bf47c195f5c515ab2fb`. O ponteiro de publicação v2 não foi trocado. A cópia baseline de retorno e o snapshot anterior foram preservados. A auditoria por linha não é importada no modelo.

No recorte janeiro–setembro, agregação da fato v3 retornou CBO 322205 Técnico de enfermagem: 39.898; CNAE 8610 Atividades de atendimento hospitalar: 56.402; UF cadastral SP: 210.843. Os indicadores gerais esperados permanecem 624.843, 525.062 elegíveis e 99.781 fora da silhueta. A localização descreve sede do empregador, não local do acidente. Município não foi integrado.

O processo geográfico foi validado para a Composição B atual e possui limites fixos de competências e 624.852 registros; não se trata de reprocessamento genérico para snapshots futuros. A leitura CSV decodifica linhas completas em memória; outros campos pessoais não são exibidos ou persistidos no diagnóstico. Revisão de privacidade reforçou supressão de células pequenas e complementar, com testes de fronteira; não prova ausência de toda inferência entre publicações anteriores.


## Aprovação manual e escopo efetivamente confirmado

O usuário informou que homologou manualmente o **PBIP principal configurado com o snapshot v3**, confirmou que os **filtros estão funcionando perfeitamente** e que **nenhuma funcionalidade anterior foi perdida**. Este é um resultado reportado pelo usuário, separado das validações técnicas e automatizadas do Codex. A confirmação descreve a avaliação geral do relatório e dos filtros; não enumera testes individuais de cada atributo, combinações, tooltip, cada visual ou persistência após sucessivas reaberturas. Não atribuímos a esses cenários confirmação individual.

As evidências estruturais e analíticas registradas acima indicam que a fato preserva 624.852 linhas e seus 12 atributos anteriores, com somente `uf_empregador_key` acrescido; não houve deduplicação. No período janeiro–setembro, os indicadores de referência são 624.843 registros, 525.062 elegíveis e 99.781 fora da silhueta. As agregações v3 documentadas são CBO 322205: 39.898; CNAE 8610: 56.402; UF cadastral SP: 210.843. Esses resultados são reconciliações do snapshot/processamento e não devem ser apresentados como execução manual no Desktop. Na regressão final foram executados 104 testes (103 aprovados e 1 ignorado), além de 7 testes geográficos, 6 de materialização, 6 de CBO e autotestes CNAE aprovados. A revisão independente não apontou bloqueio estrutural adicional, preservadas as ressalvas descritas. O Gitleaks no conteúdo preparado não identificou vazamentos.

### Retorno seguro à versão v2

**Avaliação estrutural:** trocar apenas `CaminhoPublicacaoCAT` para o snapshot v2 preservado é compatível com a implementação atual de Power Query/TMDL: as consultas distinguem `cat-dimensional-v2` e `cat-dimensional-v3`; para v2, CBO/CNAE recebem as colunas legadas, os atributos novos recebem valores vazios, `uf_empregador_key` é criado como nulo e DimUFEmpregador fica sem linhas. Isso permite conservar no modelo a estrutura v3 enquanto lê o esquema v2. Assim, estruturalmente, parâmetro + modelo atual são suficientes para retorno; não é preciso substituir o modelo por uma versão antiga. Em cópia técnica isolada, o configurador foi executado com o snapshot v2 e sua verificação passou com 624.852 linhas. Isso confirma a configuração e validação dos arquivos, mas não a execução M: a atualização no Desktop continua pendente.

**Procedimento seguro:** preserve o relatório principal aprovado e não aplique rollback nele. Feche todas as instâncias do Power BI Desktop. Faça uma cópia técnica isolada do projeto com scripts, PBIP e snapshot v2, e mantenha a configuração local de produção intacta. Dentro da raiz dessa cópia, confira que o script e os caminhos pertencem à cópia; somente então use `python scripts/configurar_powerbi.py --snapshot <nome-v2-preservado>`; confirme que o comando validou o manifesto e os CSVs v2 e que o parâmetro local aponta à pasta imutável v2. Abra a cópia, atualize todas as consultas e confirme reconciliação das contagens e ausência de erros de esquema. Se isso falhar, interrompa a cópia e restaure nela, em conjunto, o PBIP/modelo semântico compatível com v2 e a respectiva configuração v2. Só considere o retorno demonstrado após essa atualização isolada; não troque o ponteiro publicado nem altere o relatório principal aprovado.

### Limitações e encaminhamento

- A localização integrada é a **UF/região cadastral do empregador**, não o local do acidente; não renomear nem interpretar esse recorte como geografia de ocorrência.
- CNAE é associação estrutural por prefixo da classe e não comprova subclasse, estabelecimento, atividade efetiva no evento ou equivalência semântica histórica.
- A versão/vigência histórica da referência CBO aplicável a cada CAT, os termos de redistribuição e o licenciamento do conteúdo não foram confirmados. O conteúdo bruto permanece no cache local ignorado; hashes, versão observada, URLs e limitações estão em [referências oficiais](../../pesquisas/fase-4-2-5-referencias.md).
- Município, CID-10 e UF de ocorrência permanecem bloqueados/não integrados. A ausência decorre, respectivamente, de decisão de escopo e de insuficiência ou anomalia semântica nas fontes avaliadas; não reconstruir esses campos por inferência.
- O enriquecimento habilita recortes descritivos por hierarquia ocupacional CBO, classe e hierarquia CNAE disponível e UF/região cadastral do empregador. São possibilidades analíticas para a futura Fase 4.3, ainda não autorizada; contagens não são taxas nem medidas de risco.
- A transformação geográfica foi limitada à Composição B e às competências documentadas; não assumir reprocessamento genérico para novas publicações.

**Decisão:** aprovada a entrega funcional v3 pelo usuário. A Fase 4.2.5 encerra-se tecnicamente após a conclusão das verificações finais de regressão, revisão independente e Gitleaks e do versionamento/exportação autorizados. A aprovação não declara licença resolvida, não confirma individualmente todos os cenários e não autoriza iniciar a Fase 4.3.
