# Fase 4.2.5 — agentes causadores e natureza da lesão

**Consulta:** 02/12/2026
**Estado:** diagnóstico e proposta de correspondência; sem alteração de dados, pipeline, dimensões, modelo semântico ou PBIP.

## Escopo e método

O manifesto local de qualidade registra nove recursos, janeiro a setembro de 2026, com 830.893 linhas processadas. A leitura agregada em memória inspecionou P1 (`Agente Causador Acidente`) e P14 (`Natureza da Lesão`), preservando os textos originais e sem acessar ou exportar o identificador do empregador, nascimento ou qualquer linha individual. As contagens são de linhas de arquivos CAT; repetições entre competências não foram deduplicadas e não representam CATs, acidentes ou trabalhadores únicos. A regra de ausência foi normalizada para caixa, acentuação e espaços, sem alterar rótulos no dado. Frequências abaixo de 20 e valores complementares que pudessem revelá-las foram suprimidos.

## Observações nos recursos CAT

| Campo | Valores distintos observados | Frequência de marcador de ausência | Uso atual |
|---|---:|---:|---|
| Agente causador (P1) | 274 | 5.643 | Categoria textual original; não contém código oficial validado |
| Natureza da lesão (P14) | 28 | Suprimida | Categoria textual original; não contém código oficial validado |

Os totais de valores distintos incluem rótulos e marcadores observados. Nenhum rótulo de baixa frequência é reproduzido aqui; a frequência de marcador da natureza da lesão também não é divulgada porque está abaixo do limiar. O contrato atual mantém as categorias como texto, identifica estados de ausência e preserva valores desconhecidos, sem remapeamento automático ([contrato CAT](../dados/contrato-cat-piloto.md), [contrato dimensional](../arquitetura/contrato-dimensional-cat-2026.md)).

## Referências oficiais e alcance

| Instituição / edição | Classificação e granularidade | Disponibilidade, cobertura e evidência | Limitações para a CAT pública |
|---|---|---|---|
| eSocial, Leiautes S-1.3 consolidados até NT 08/2026; tabelas do Anexo I | Tabela 14: agente causador do acidente, código e descrição. Tabela 15: situação geradora/agente causador e situação geradora de doença profissional, código, descrição e aplicação. Tabela 17: natureza da lesão, código e descrição. | A [documentação técnica oficial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/documentacao-tecnica) lista os leiautes HTML/PDF até NT 08/2026; a página informa implantação em produção em 01/12/2026. O [Anexo I, Tabelas, S-1.3 NT 07/2026 rev. 20/10/2026](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/tabelas.html) expõe as Tabelas 14, 15 e 17. A [NT 08/2026](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/nota-tecnica-s-1-3-08-2026.pdf) registra que sua mudança em tabela foi na Tabela 19; a fonte atualizada foi consultada em 02/12/2026. | O leiaute eSocial usa códigos explícitos e campos estruturados; o microdado CAT público analisado traz descrição textual sem código correspondente. A tabela oficial define possibilidades e regras de preenchimento, mas não comprova qual código gerou cada rótulo exportado pelo INSS. |
| eSocial, Manual de Orientação S-1.3, seção do evento S-2210 | Regras de preenchimento do grupo de agente causador e da natureza da lesão. | A página oficial de [documentação técnica eSocial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/documentacao-tecnica) lista o manual S-1.3 e suas orientações; a seção 9.3 do MOS determina informar parte do corpo diretamente atingida conforme Tabela 13; a seção 10 orienta escolher hipótese das Tabelas 14 ou 15 para agente causador. | O conceito, campos e momento de vigência do evento S-2210 pertencem ao eSocial. Não demonstram equivalência automática com a extração pública CAT, seus rótulos limitados ou eventuais regras históricas de geração. |

### Distinção dos conceitos

- **Observação:** as dimensões locais têm 274 rótulos de agente e 28 de natureza no universo de linhas analisado, enquanto as tabelas do eSocial fornecem códigos e descrições. A CAT pública não entrega o código de origem para esses campos.
- **Observação:** a Tabela 14 classifica agentes causadores; a Tabela 15 inclui situações geradoras e aplicação; a Tabela 17 classifica naturezas de lesão. Elas não são uma única lista intercambiável. A regra do eSocial para S-2210 pode escolher agente na Tabela 14 ou na 15; natureza vem da Tabela 17.
- **Hipótese:** parte das descrições da CAT pode corresponder lexicalmente a descrições ou prefixos das tabelas, mas rótulo igual/parcial não prova código, versão, significado ou regra de origem. Truncamento, abreviação, variantes e categorias compostas podem tornar a correspondência ambígua.
- **Recomendação:** não substituir rótulos nem atribuir códigos presumidos às dimensões atuais. Até a validação de uma tabela de correspondência aprovada, preservar os campos originais e deixar o estado da associação explícito.

## Proposta de investigação sem integração

Se o usuário autorizar uma etapa posterior de correspondência, produzir um artefato separado de pesquisa (sem gravar no PBIP) com uma linha por rótulo original e campos: rótulo literal; normalização usada apenas na comparação; campo de origem; edição/data de vigência da tabela oficial; número e código da tabela eSocial candidata; descrição oficial; regra de comparação; candidatos concorrentes; evidência; estado (`exato`, `prefixo truncado inequívoco`, `ambíguo`, `sem candidato`, `marcador de ausência`); e revisão humana.

### Critérios recomendados

1. Obter a versão oficial aplicável ao período e registrar URL, edição, data de consulta, arquivo e SHA-256; preservar também versões anteriores necessárias para histórico.
2. Começar por igualdade após normalização não destrutiva. Tratar prefixos somente como candidatos e contar quantos códigos oficiais compartilham cada prefixo; prefixo com múltiplos candidatos deve permanecer ambíguo.
3. Avaliar agentes separadamente contra Tabela 14 e Tabela 15. Não converter categorias de situação/causa em natureza da lesão.
4. Para natureza, comparar exclusivamente à Tabela 17. Não usar agente, CBO, anatomia, CID ou contexto para imputar natureza ausente.
5. Usar cobertura ponderada por Registros de CAT e quantidade de rótulos distintos; divulgar os dois números, estados ambíguos e ausências. Suprimir células abaixo de 20 e evitar cruzamentos raros.
6. Fazer revisão semântica documentada por responsável, com amostras de rótulos já agregadas e sem identificadores pessoais, antes de qualquer incorporação ao modelo. Registrar rejeições e exceções, sem forçar todos os registros a um código.

## Pendências e recomendação ao orquestrador

- Solicitar documentação do INSS sobre proveniência, edição e regra de formação dos campos de texto P1 e P14 e sobre eventual truncamento na exportação pública.
- Fazer correspondência quantitativa controlada somente após fixar a fonte/eSocial aplicável ao período, preservar a referência oficial e autorizar especificamente a etapa; esta nota não afirma cobertura de código ainda não testada.
- Manter as dimensões atuais e o grão de Registros de CAT até uma decisão explícita. Esta proposta não muda arquitetura nem aplica classificação.
