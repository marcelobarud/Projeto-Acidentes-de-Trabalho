# Fase 3.2 — Indicadores e medidas DAX

Complemento de diagnóstico, testes e situação atual: [Fase 3.2.1](fase-3-2-1.md).

**Estado: em andamento; homologação completa pendente.** Uma cópia isolada do PBIP foi carregada no Desktop e consultada no motor DAX. As verificações descritas abaixo são parciais; interações entre visuais e alguns contextos solicitados continuam pendentes.

## Escopo e evidências

A fato mantém uma linha por registro de CAT, inclusive as repetições residuais. O modelo preserva o calendário em M, o relacionamento ativo por data do acidente e o inativo por data de emissão. O parâmetro do PBIP continua dependente da configuração local do snapshot. O catálogo descreve as expressões e limitações: [Catálogo de medidas](../../arquitetura/catalogo-medidas-cat-2026.md).

O inventário inicial tinha quatro medidas técnicas. A versão atual tem 47: quatro preservadas com descrições e pastas acrescentadas e 43 novas; nenhuma das originais foi removida. Os grupos usam medidas genéricas em conjunto com as dimensões, além de medidas específicas para cobertura, qualidade, tempo e rankings.

O snapshot ativo validado é `snapshot-cc577a9d48b9fb090f0d2e7b`, identidade `cc577a9d48b9fb090f0d2e7bff2dd1b652ec5624c0dc530112dd28cd7f20ff4b`; SHA-256 do manifesto `1130c02da65ef7163ae537eda34409fc5cd3d72da58717c23b3804f8db02d42d`. A validação Python verificou hashes, esquemas, referências e contagens. Agregação independente das linhas e dimensões reproduziu os totais de cada recorte e a divisão integral entre elegíveis e não elegíveis. A consulta DAX na cópia carregada reproduziu todos os valores seguintes:

| Contexto | Registros de CAT | Elegíveis | Não elegíveis |
|---|---:|---:|---:|
| Composição B integral | 624.852 | 525.070 | 99.782 |
| Ocorrência jan–set | 624.843 | 525.062 | 99.781 |
| Ocorrência outubro parcial | 9 | 8 | 1 |
| Emissão jan–set | 624.653 | Não aferido nesta execução | Não aferido nesta execução |

Os filtros isolados reproduziram Mãos 174.701, CNAE 8610 56.402, CBO 322205 39.898, Feminino 225.233 e CNAE ausente 21.897. Sexo útil por Feminino ou Masculino soma 585.907; Indeterminado soma 1.089 e Não Informado 37.856. A agregação independente Python levou cerca de 6,6 s em execução local; não é benchmark do motor DAX.

Na cópia isolada, a carga do snapshot foi concluída por comando TMSL e as 41 medidas da primeira versão foram executadas no motor. As seis medidas acrescentadas depois também foram consultadas. As contagens e filtros acima foram reproduzidos em DAX. Sob Mãos, os denominadores foram 624.852 e 525.070; as participações, 27,96% e 33,27%. Com Mãos e Feminino, foram 58.731 registros, denominadores 225.233 e 185.246 e participações 26,08% e 31,70%. A cobertura integral foi 84,03%. Os tempos observados das consultas iniciais variaram de 3,9 a 192,6 ms e o refresh de cópia isolada levou 16,5 s; são observações locais, sem controle de cache ou repetição estatística.

No teste combinado de Mãos e Pés, CNAE 8610 e sexo Feminino, DAX e agregação independente Python coincidiram: 21.874 registros selecionados, denominador geral 42.844 e elegível 37.161, com participações de 51,05% e 58,86%. Os dois denominadores preservaram os filtros de CNAE e sexo e removeram os filtros anatômicos no cenário testado.

No eixo mensal de ocorrência, o acumulado alcançou 624.843 em setembro e 624.852 em outubro. O acumulado anual explícito reproduziu esses totais e retornou vazio em novembro. Janeiro não teve mês anterior disponível; outubro parcial não foi comparado. Seleção descontínua jan+mar retornou vazio para comparação, e novembro retornou vazio para contagem, acumulado, comparação e cobertura. A média jan–set foi 69.427. Essas consultas não substituem testes das interações entre visuais.

## Contexto e limitações

Os denominadores anatômicos propostos removem os filtros de `DimAnatomia` e preservam os filtros das demais dimensões. O geral inclui os registros não elegíveis; o complementar considera somente os elegíveis. A cobertura divide elegíveis pelo total. A remoção também alcança filtros anatômicos deliberados; distinguir sua origem de seleções do visual requer decisão de interface e testes na Fase 4.2. Categorias genéricas continuam identificáveis e não há lateralidade.

As comparações propostas são restritas a um mês calendário completo de jan–set/2026 e seu mês anterior dentro da mesma janela, sem interpretar ausência como zero. Outubro permanece cauda parcial. Seleções múltiplas ou descontínuas e contextos sem dados precisam de teste funcional. A cobertura temporal dos arquivos não comprova completude das ocorrências.

## Revisão e pendências

A revisão independente estática identificou problemas na primeira versão para sexo útil, comparação de períodos, acumulado, média e rankings. As expressões foram ajustadas e verificadas no motor. O Desktop também rejeitou inicialmente a propriedade `description` no TMDL; a conversão para comentários `///` permitiu a abertura e a consulta. O teste identificou que o ranking anatômico inicial retornava 1 para todos os grupos quando incluída a coluna de ordenação. A correção incorporou essa coluna ao conjunto de candidatos: consulta independente com grupo e ordem retornou Mãos 1, Pés 2, Braços 3 e Cabeça 4. A revisão confirmou uma ordem por grupo e não identificou outro achado bloqueante nesse cenário. Rankings CNAE, CBO, natureza e agente foram executados; foi observado empate denso no CNAE. A hierarquia grupo–descrição e seleções externas exigem teste na prototipação. Permanecem pendentes reconciliação independente de outros indicadores e contextos, avaliação complementar de desempenho e interações entre visuais, inclusive categorias desconhecidas.

O DESIGN incorpora a diretriz aprovada de corpo bidimensional com aparência tridimensional, sem definir tecnologia ou geometria. A composição B segue provisória e a consulta ao INSS permanece aguardando resposta. Não houve autorização para avançar automaticamente à fase seguinte.

A suíte executou 78 testes, com 77 aprovados e um ignorado por indisponibilidade de links simbólicos no Windows. A varredura Gitleaks do histórico não encontrou segredos. Os únicos arquivos rastreados em `data/` são os agregados do AEPS; os microdados CAT e snapshots não estão rastreados.
