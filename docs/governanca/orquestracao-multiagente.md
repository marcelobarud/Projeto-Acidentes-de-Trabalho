# Orquestração multiagente no Codex

## Estrutura e responsabilidades

O agente da sessão atual é o orquestrador. O modelo e o reasoning effort da sessão são escolhidos pelo usuário. O projeto não define esses valores no nível principal. O orquestrador interpreta o pedido, planeja, decide sobre arquitetura, define o aceite, delega, integra, trata achados, homologa, documenta e faz os commits autorizados.

| Perfil em `.codex/agents/` | Modelo e effort | Responsabilidade |
|---|---|---|
| `researcher.toml` | `gpt-6-luna` · `high` | Fontes oficiais, classificação, metodologia, disponibilidade, evidências e possibilidades analíticas. |
| `data-engineer.toml` | `gpt-6-luna` · `high` | Ingestão, transformação, qualidade, cargas incrementais e testes no escopo aprovado. |
| `bi-developer.toml` | `gpt-6-luna` · `high` | Power Query, modelo, DAX, páginas e visuais autorizados, com validação estrutural e funcional. |
| `qa-docs.toml` | `gpt-6-luna` · `high` | Aceite, reprodução, testes, documentação, rastreabilidade e procedimentos de exportação. |
| `reviewer.toml` | Herdados diretamente do orquestrador | Revisão independente e somente de leitura, com achados por severidade, evidência e impacto. |

A configuração habilita os subagentes e usa `agents.max_concurrent_threads_per_session = 3`. O limite exclui a principal. Encerre as threads concluídas. O CLI instalado também reconhece `agents.max_depth = 1`, usado para restringir a delegação ao primeiro nível. A flag `features.multi_agent_v2` ativa a implementação nativa presente na versão instalada. Os cinco perfis usam os campos nativos `name`, `description` e `developer_instructions`. [Subagentes](https://developers.openai.com/codex/subagents) · [Referência de configuração](https://developers.openai.com/codex/config-reference)

## Herança e fluxo

Ao delegar ao reviewer, o orquestrador solicita diretamente o perfil pelo nome, sem parâmetros de modelo ou effort. A precedência documentada resolve argumentos de delegação, defaults de `[agents]` e valores do pai, nessa ordem, antes de aplicar valores declarados pelo custom agent. O TOML do reviewer omite os dois campos e a configuração deste projeto omite defaults de subagentes. Se a configuração efetiva trouxer overrides externos ou se a sessão resolver um modelo diferente, registre a divergência e não trate o reviewer como homologado. Mantenha as preferências globais e de outros projetos intactas. O reviewer não usa Luna como fallback. [Precedência dos campos de agente](https://developers.openai.com/codex/subagents)

Para tarefas pequenas, o orquestrador pode executar diretamente. Para entregas relevantes, inspecione e planeje, delegue frentes independentes, consolide os retornos, solicite a revisão, corrija e valide. Atualize os registros, faça o commit autorizado e confira a exportação. Subagentes não delegam a outros subagentes. Organize a escrita por arquivos exclusivos e respeite dependências. Decisões pendentes do usuário permanecem com o orquestrador.

**Contrato de delegação.** Informe objetivo, contexto mínimo, escopo, arquivos autorizados, restrições, aceite, validações e retorno esperado. Solicite atividades, arquivos, evidências, testes, resultados, limitações, pendências e recomendações.

Exemplos de delegação:

- **Researcher** — confira a cobertura de uma competência usando o catálogo oficial; edite somente a nota de fontes; devolva URL, data e limites da comparação.
- **QA & Docs** — teste o exportador em repositórios temporários; edite somente a suíte delegada; devolva cenários, comandos, resultados e lacunas.
- **Reviewer** — revise o diff em modo de leitura; devolva achados por severidade com arquivo e linha, evidência e impacto; informe quando não houver achados acionáveis.

## Homologação e manutenção

1. Parseie os TOMLs em Python com `tomllib` e verifique exatamente quatro executores Luna High e um reviewer sem overrides. Confirme que a configuração de projeto não fixa o modelo principal.
2. Em uma sessão nova do Codex com o projeto carregado, confira o limite, o estado da flag e a ausência de defaults por meio da configuração efetiva. Confira a disponibilidade de `gpt-6-luna` com `high` no catálogo do runtime. Esses controles verificam a configuração e a disponibilidade, além de orientar a investigação de overrides.
3. Peça ao principal um teste de leitura por perfil nomeado. Emita três delegações mantendo as threads abertas, verifique o bloqueio do quarto e abra novamente após liberar uma vaga.
4. Acione `reviewer` diretamente e compare o modelo e o effort efetivos com o pai. Use o evento estruturado `subAgentActivity`, quando disponível, ou os dados de sessão do cliente para verificar modelo e effort. O texto produzido pelo próprio filho é evidência de retorno, e não de modelo. Registre separadamente reconhecimento do perfil, execução, retorno e metadados efetivos.
5. Repita a homologação ao mudar o CLI, as flags, os perfis ou a seleção de modelos. Rode `codex app-server --strict-config --print-startup-config` como triagem. Evite imprimir a configuração inteira ou eventos brutos que possam conter dados da sessão. [Codex App Server](https://developers.openai.com/codex/app-server)

As evidências da instalação testada e o estado da homologação estão no [relatório da Fase 1.1](../relatorios/fases/fase-1-1.md).
