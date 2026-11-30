# Fase 1.1 — Fundação de governança e orquestração

**Data da verificação:** 29/11/2026. **Referência inicial:** `481c6d3`, encerramento da Fase 1.

## Entrega

Na inspeção, a branch era `main`, um commit à frente de `origin/main`. Havia um ZIP de compartilhamento da Fase 1 em `docs/`, sem alterações rastreadas pendentes, `AGENTS.md` local, configuração de agentes do projeto, pasta de exportação na raiz ou `core.hooksPath` definido. O AGENTS.md do ProjetoBI foi consultado em leitura e serviu de referência para inspeção prévia, escopo e revisão. A documentação desta fase aplica essas práticas ao projeto de acidentes de trabalho.

| Entrega | Evidência |
|---|---|
| Regras do repositório | [AGENTS.md](../../../AGENTS.md) e [docs/projeto.md](../../projeto.md) |
| Configuração nativa | [Configuração local](../../../.codex/config.toml) e [perfis](../../../.codex/agents/) |
| Procedimentos de trabalho | [Orquestração multiagente](../../governanca/orquestracao-multiagente.md) e [exportação documental](../../governanca/exportacao-documental.md) |
| Automação local | [Exportador Python](../../../scripts/exportar_documentos.py) e [testes](../../../tests/test_exportar_documentos.py) |

A pasta operacional da raiz e o ZIP legado ficam ignorados. Os originais permanecem no Git. As decisões analíticas da Fase 1, o PBIP, os extratores e o piloto mantêm o estado anterior.

## Validação da exportação

Os 12 testes em repositórios temporários passaram. A suíte cobre adição, modificação, renomeação, exclusão, divergência entre HEAD, índice e área de trabalho, idempotência, caminhos Unicode com espaços, limpeza da cópia anterior, commit apenas técnico, destino ocupado e mudança de HEAD antes e depois da troca. A revisão independente reproduziu dois problemas de diferenças de caixa no Windows e uma possibilidade de corrida entre publicação e mudança de HEAD. Foram adotadas rejeição de aliases e colisões de caminhos, serialização de exportações e checagem da referência antes e após a troca. As verificações também incluem Gitleaks, sintaxe Python, TOML e conferência do índice.

## Homologação no Codex

| Nível | Evidência observada |
|---|---|
| Configuração válida | `codex-cli 0.171.0-alpha.13.2`. Modo estrito aceitou a configuração. O App Server devolveu os valores do projeto em `config/read`, com multiagentes habilitados, limite três, profundidade um e defaults de modelo e effort ausentes. |
| Disponibilidade do modelo | `model/list` retornou `gpt-6-luna` e incluiu `high` entre os efforts suportados. |
| Perfis reconhecidos e retorno | Sonda efêmera, somente leitura. Os perfis `researcher`, `data-engineer`, `qa-docs`, `bi-developer` e `reviewer` foram chamados pelo nome e responderam dentro do escopo da sonda. |
| Modelo e effort dos executores | Eventos de criação `subAgentActivity` registraram `gpt-6-luna` e `high` para os quatro executores, sem override de delegação. |
| Herança do reviewer | A sonda reportou `gpt-6.2-sol` e `medium` na abertura da sessão principal. O evento de criação registrou os mesmos valores no reviewer, acionado diretamente e sem override. Esses valores pertencem à sonda. A política do projeto continua vinculada à escolha de cada sessão. |
| Concorrência | A segunda sonda registrou pico de três filhos ativos. A tentativa de abrir o quarto foi recusada com `collab spawn failed: agent thread limit reached`. Após liberar uma vaga, o quarto perfil abriu e respondeu. A primeira tentativa havia sido inconclusiva porque dois filhos já tinham terminado. |
| Limite do ensaio | A sonda efêmera precisou iniciar filhos sem cópia do histórico. A espera por comando de terminal falhou no modo de leitura, mas os três filhos ainda estavam ativos na tentativa bloqueada. A recarga retroativa neste chat Desktop e a tentativa de delegação recursiva não foram testadas. |

O App Server fornece os metadados resolvidos para criação dos filhos. O retorno textual sustentou apenas a verificação de escopo e entrega. [Subagentes](https://developers.openai.com/codex/subagents) · [Configuração](https://developers.openai.com/codex/config-reference) · [App Server](https://developers.openai.com/codex/app-server)

## Decisões registradas

| Decisão | Justificativa e impacto | Estado |
|---|---|---|
| Usar o HEAD e o primeiro pai para o pacote documental | Permite revisão incremental pela edição realmente commitada. Exclusões e renomeações ficam no manifesto. | Implementada |
| Executar o exportador após cada commit com instrução no AGENTS.md | A rotina permanece portável no Git para Windows, inclusive em clones sem hooks instalados. | Implementada |
| Configurar Luna High por perfil executor e herdar no reviewer | Mantém o orquestrador sob a escolha do usuário e permite revisão independente no mesmo modelo e effort. | Validada na sonda nativa |
| Limitar a concorrência a três filhos e manter delegação no primeiro nível | Evita sobreposição de escrita e mantém a integração e o aceite sob responsabilidade do orquestrador. | Concorrência validada e profundidade verificada na configuração efetiva |
