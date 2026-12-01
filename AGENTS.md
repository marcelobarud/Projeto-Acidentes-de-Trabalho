# Orientações do projeto para o Codex

## Contexto e escopo

- Este portfólio analisa acidentes de trabalho no Brasil com fontes públicas oficiais. Python prepara os dados. Power BI em PBIP, com Deneb como opção inicial, é a camada analítica. O projeto é versionado com Git e GitHub.
- Leia [docs/projeto.md](docs/projeto.md), o relatório da fase e os documentos pertinentes. Inspecione a branch, o HEAD, o índice e as alterações locais antes de editar. Preserve o trabalho do usuário.
- Consulte o [plano diretor visual](docs/governanca/plano-diretor-visual.md) antes de executar as próximas fases; cada etapa depende de direcionamento do usuário.
- Trabalhe por incrementos autorizados. Prefira soluções simples, reproduzíveis e justificadas. Registre hipóteses, evidências, recomendações, decisões aprovadas e falhas de validação com estados distintos.
- O PBIP existente é uma prova de conceito. Preserve a ideia da visualização anatômica e a possibilidade de expandir as análises. Geometria, tecnologia, layout e implementação podem evoluir em fases autorizadas.
- Consulte o [DESIGN.md](DESIGN.md) em tarefas que envolvam interfaces ou componentes visuais.

## Dados e Power BI

- Priorize a fonte oficial. Registre órgão, recurso, URL, competência, versão, data de coleta e hash quando aplicáveis. Preserve os originais fora do Git e valide esquema, codificação, domínios, nulos, contagens e regras de transformação.
- Diferencie ocorrência, emissão e competência de publicação. Use **Registros de CAT** para os microdados até haver evidência que permita identificar acidentes ou trabalhadores únicos. Repetição em campos observáveis não justifica remover linhas. Registre a situação de CAT, o período e a edição ao confrontar o AEAT ou o AEPS. Confirme a compatibilidade da população, geografia e exposição antes de propor taxas.
- Preserve rótulos originais, evidências e versões das classificações. Mantenha categorias anatômicas genéricas ou ambíguas identificáveis. Use lateralidade e UF de ocorrência somente após validar sua disponibilidade, semântica e qualidade. [Evidências da Fase 1](docs/relatorios/fases/fase-1.md)
- Proteja dados pessoais, inclusive valores potencialmente identificadores em campos de empregador, datas de nascimento e combinações raras. Mantenha brutos, credenciais, caches e arquivos temporários fora do Git e da exportação.
- Mantenha íntegros PBIP, PBIR, TMDL e as referências relativas. Ao evoluir o modelo, explicite grão, papéis de data, relacionamentos, medidas DAX, unidades e denominadores. Valide contexto de filtro e casos sem dados.
- Documente as regras analíticas e o vínculo de campos no Deneb. Considere legibilidade, acessibilidade e consistência da escala. Valide os esquemas e, quando aplicável, teste no Power BI Desktop. Registre separadamente validação estrutural e funcional.

## Orquestração

- O agente da sessão atual é o orquestrador e usa o modelo e o reasoning effort escolhidos pelo usuário. Ele planeja, define arquitetura e critérios, coordena, integra, corrige, homologa, documenta e executa os commits autorizados.
- Delegue quando houver benefício em paralelismo, especialização ou revisão. Delimite objetivo, contexto, arquivos, restrições, aceite, testes e formato de retorno. Mantenha até três subagentes abertos simultaneamente e encerre os concluídos. Atribua arquivos distintos aos executores quando houver trabalho paralelo.
- Os quatro perfis executores usam `gpt-6-luna` e `high`. O orquestrador aciona diretamente o `reviewer`, que herda o modelo e o effort do agente principal. Evite defaults coletivos ou argumentos que sobrescrevam essa herança. Registre indisponibilidade ou divergência sem escolher um modelo substituto automaticamente.
- Faça revisão independente de entregas relevantes ou com risco significativo. O reviewer apenas relata achados com severidade e evidência. Subagentes não delegam, não fazem commits e não tomam decisões que dependam do usuário. [Perfis, contrato e homologação](docs/governanca/orquestracao-multiagente.md)

## Documentação, Git e exportação

- Use `docs/projeto.md` como índice e registro central de decisões. Organize pesquisas, arquitetura, dados e relatórios por assunto. Registre decisões relevantes com data, justificativa, evidência, impacto e estado. Encerre cada fase com um relatório consolidado.
- Faça commits locais somente quando autorizados, dentro do escopo e com mensagens em português do Brasil. Revise o índice, execute os testes aplicáveis e rode Gitleaks no encerramento de fases. Push, merge, publicação e operações destrutivas exigem autorização.
- Após **cada commit local**, execute `python scripts/exportar_documentos.py` ou verifique a execução equivalente. A pasta ignorada `docs/Ultimos_Documentos/` deve conter as versões do **HEAD** dos documentos adicionados, modificados ou renomeados, nos caminhos originais relativos. O ZIP ignorado `docs/Ultimos_Documentos.zip` deve espelhar a pasta. `COMMIT.md` identifica o commit, o primeiro pai, as mudanças documentais, as exclusões, a quantidade exportada e a data da exportação.
- Confira a lista de arquivos, o hash do manifesto e a igualdade do ZIP. Commits sem mudanças documentais geram só o manifesto em ambos. Não acumule arquivos antigos, não use alterações locais e não inclua código, arquivos internos PBIP, bases, temporários, credenciais ou informações pessoais. A pasta e o ZIP são cópias operacionais e a atualização não gera commit. [Política de exportação](docs/governanca/exportacao-documental.md)
- Documentação estruturada só entra por caminho exato na lista de permissão do exportador. Revise o conteúdo ao incluir ou alterar um desses arquivos. Preserve apenas metadados documentais ou agregados sem informações pessoais.
