# Fase 1 — Exploração de dados e consolidação técnica

**Conclusão em 29/11/2026.** A prova de conceito está apta a orientar um piloto. Foram examinados **125.208 registros** em três recursos públicos da CAT, em dois layouts. A amostra sustenta análises iniciais de volume e região anatômica ampla. A granularidade de acidente único, o detalhamento geográfico da ocorrência e taxas próprias requerem evidências adicionais.

## O que foi executado

- [Auditoria técnica](auditoria-tecnica.md). Inspeção do repositório no commit `cc22507`, validação dos scripts em cópia temporária, verificação de esquemas PBIR e teste funcional do mapa no Power BI Desktop.
- [Inventário de fontes oficiais](../../pesquisas/fontes-oficiais.md). Catálogos, períodos, formatos, granularidades, coberturas, termos e diferenças entre os registros previdenciários, sanitários, de trabalho e amostrais.
- [Perfil dos microdados CAT](../../dados/perfil-cat.md). Proveniência e hashes dos três recursos, layout posicional, preenchimento, datas, domínios, repetições observadas e limites de identificação.
- [Proposta de dicionário anatômico](../../dados/dicionario-anatomico.md). Correspondências preliminares entre AEPS, CAT e Tabela 13 do eSocial, com categorias ambíguas e regras de exibição.
- [Arquitetura, modelagem e inventário analítico](../../arquitetura/pipeline-e-modelagem.md). Grão de linha publicada, contrato de dados, governança de versões e prioridades para o piloto.

## Resultados dos arquivos CAT

| Competência nominal | Registros CSV | Colunas | Ocorrência no mês | Emissão no mês | Ambas no mês | Linhas idênticas excedentes |
|---|---:|---:|---:|---:|---:|---:|
| Maio/2023 | 57.499 | 24 | 47.286 | 57.499 | 47.286 | 4 |
| Dezembro/2025 | 126 | 27 | 12 | 126 | 12 | 0 |
| Agosto/2026 | 67.583 | 27 | 51.872 | 67.383 | 51.746 | 22 |

Os CSVs usam CP1252 e ponto e vírgula. Há cabeçalhos repetidos e também chaves repetidas nos JSONs, o que torna necessário preservar as posições de origem. Nenhuma repetição observada foi removida. A amostra não expõe identificadores explícitos de CAT, acidente ou trabalhador. `Tipo Acidente` descreve motivo, enquanto a classificação da comunicação em inicial, reabertura ou óbito não pôde ser reconstruída. A nomenclatura permanece **Registros de CAT**. O código CID estava vazio nos 67.583 registros de agosto/2026.

O recurso de dezembro/2025 concentra as emissões de suas 126 linhas em uma única data e fica fora da estimativa de capacidade. O glossário descreve a geografia do empregador como sede. A tabulação conjunta mostrou combinações de UFs de ocorrência e empregador muito concentradas e raríssima coincidência nos pares válidos, observação que exige confirmar o domínio ou obter esclarecimento do INSS. Como exemplo, entre os registros de agosto/2026, **21.847** pareiam SP na UF do empregador e MA na UF da ocorrência. A evidência não permite corrigir a UF de ocorrência por inferência.

O campo de parte atingida estava preenchido nas três amostras. A largura observada diminuiu de 45 para 20 caracteres, criando rótulos que podem representar mais de um código do eSocial. O agrupamento amplo ainda é possível para as colisões identificadas, e o código e a subcategoria permanecem indefinidos nesses casos. O estudo mantém os grupos do mockup e deixa lateralidade fora do escopo analítico até surgir evidência suficiente. [Perfil CAT](../../dados/perfil-cat.md) · [Dicionário preliminar](../../dados/dicionario-anatomico.md)

## Comparação entre CAT, AEAT e AEPS

Os anuários organizam os acidentes em **com CAT registrada** e **sem CAT registrada**. A segunda categoria inclui benefícios de natureza acidentária sem CAT associada nos critérios da publicação. A competência nominal de um ZIP é um rótulo de publicação. As datas de ocorrência e de emissão foram comparadas separadamente. A nota metodológica do AEPS 2025 se refere às CAT entregues e aos benefícios concedidos no ano civil. A documentação histórica do AEAT menciona a data de ocorrência para a contabilização dos registros CAT. Essas descrições têm escopos diferentes e a data de emissão publicada pela CAT não comprova a data de entrega ou cadastramento. [Metodologia AEPS 2025](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/apresentacao-acidentes-de-trabalho) · [Metodologia histórica AEAT](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/saude-e-seguranca-do-trabalhador/acidente_trabalho_incapacidade/aeat-2012/subsecao-a-acidentes-do-trabalho-registrados)

| Recorte nacional | Acidentes | Com CAT | Sem CAT |
|---|---:|---:|---:|
| 2023, AEAT 2024 e AEPS 2025 | 754.382 | 661.007 | 93.375 |
| 2024, AEAT 2024 | 834.048 | 744.477 | 89.571 |
| 2024, AEPS 2025 | 849.486 | 749.718 | 99.768 |
| Diferença das edições para 2024 | +15.438 | +5.241 | +10.197 |
| 2025, AEPS 2025 | 937.988 | 829.297 | 108.691 |

Os casos de 2023 coincidiram nas três colunas. Para 2024, a mudança se concentra na classe sem CAT. As tabelas são preliminares e a diferença entre edições é observável, mas a contribuição de registros tardios, novos reconhecimentos, revisões e eventuais alterações de processamento não pôde ser decomposta. As tabelas 31.1 e 31.11 do AEPS 2025 conciliam 829.297 com CAT para o ano de 2025 e os totais por motivo. [AEAT 2024, tabela 1.8](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/AEAT-2024/secao-i-estatisticas-de-acidentes-do-trabalho/subsecao-a-acidentes-do-trabalho/capitulo-1-brasil-e-grandes-regioes/1-8-quantidade-mensal-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-no-brasil-2018-2019) · [AEPS 2025, tabela 31.1](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-1-quantidade-mensal-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-2017-2019) · [AEPS 2025, tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019)

| Âncora mensal | Referência com CAT | Registros com emissão na competência do ZIP | Diferença bruta |
|---|---:|---:|---:|
| Maio/2023, AEAT 2024 e AEPS 2025 | 57.865 | 57.499 | −366 |
| Dezembro/2025, AEPS 2025 | 61.854 | 126 | −61.728 |
| Agosto/2026 | Sem referência mensal equivalente confirmada nesta fase | 67.383 | — |

As diferenças brutas são sinais de investigação. Maio precisa de documentação sobre corte por data e escopo antes de servir como reconciliação. Dezembro evidencia cobertura incompatível com uma referência mensal nacional. O percentual de diferença não mede subnotificação. Para futuras comparações, fixar edição, data de coleta, situação de CAT, período, localidade e motivo, testar janelas adjacentes sem dupla contagem e quantificar cada filtro aplicado. Quando a semântica ou a população não puder ser igualada, manter as séries lado a lado com suas definições.

## Decisões e próximos passos

| Data | Descoberta ou proposta | Justificativa e evidência | Impacto | Estado |
|---|---|---|---|---|
| 29/11/2026 | Reusar o PBIP atual como referência de interação e o AEPS como referência oficial. | Teste funcional confirmou dados, filtros e denominadores. | Mantém a demonstração do portfólio utilizável enquanto o pipeline é investigado. | Validada |
| 29/11/2026 | Tratar cada linha publicável como um Registro de CAT. | Ausência de chaves de acidente e trabalhador nos três arquivos amostrados. | Contagens de eventos únicos permanecem indeterminadas. | Validada para as amostras |
| 29/11/2026 | Monitorar lacunas, versões e semântica geográfica. | Anomalia de dezembro/2025, datas fora de competência e concentração suspeita entre UFs. | Prioridade para manifesto e qualidade antes de séries e mapas territoriais. | Recomendada |
| 29/11/2026 | Revisar a hierarquia anatômica com rótulos truncados. | Colisões de texto alcançam mais de um código oficial e permitem apenas parte do detalhamento. | Exige aprovação das correspondências antes de alterar agrupamentos. | Pendente de aprovação |
| 29/11/2026 | Adotar uma janela piloto e um conjunto mínimo de campos. | A escala anual estimada é administrável com a arquitetura existente. | Permite medir carga e cobertura antes do modelo definitivo. | Pendente de aprovação |

**Próxima fase sugerida.** Após aprovação, montar uma carga piloto reexecutável com manifesto e contratos dos dois layouts. Priorizar volume por data de ocorrência e emissão, motivo, parte corporal ampla, CNAE e CBO conforme preenchimento. Tratar geografia da ocorrência, classificação da CAT por tipo de comunicação e taxa própria como investigações separadas.

## Limites e encerramento

A Fase 1 conclui a investigação solicitada. Permanecem em aberto a explicação oficial do lote de dezembro/2025, o significado empírico da UF de ocorrência, a elegibilidade para taxas próprias e a unidade de evento. A conclusão diz respeito à exploração de três competências, e não certifica o histórico completo. Os brutos ficaram no diretório temporário do usuário e os resultados documentados contêm apenas valores agregados.

### Validações e segurança

- Reexecução dos scripts do AEPS e do PBIP em cópia isolada, com resultados equivalentes aos arquivos versionados.
- Reexecução do perfil CAT e conferência dos SHA-256, quantidades de linhas, estrutura e repetições exatas dos três ZIPs. Compilação dos scripts Python e verificação dos links locais da documentação.
- Validação estrutural de 19 arquivos do PBIP contra seus esquemas oficiais e validação funcional no Desktop. [Evidências do protótipo](auditoria-tecnica.md#validações-da-fase)
- Conferência do `.gitignore`, do diff e do conjunto de arquivos preparados para commit. Auditado com Gitleaks 8.30.1 no histórico local e nas alterações preparadas, sem detecção de segredos.
