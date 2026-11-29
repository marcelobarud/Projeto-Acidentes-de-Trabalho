# Classificação anatômica e dicionário preliminar

Consulta em **29/11/2026**. As correspondências foram auditadas para orientar a modelagem. A tabela abaixo documenta os agrupamentos vigentes do mockup e os candidatos ao código oficial. A adoção dos códigos atribuídos na base tratada depende de revisão.

## Referência do eSocial

O S-2210 registra um código de nove dígitos para a parte atingida e um campo distinto de lateralidade. A lateralidade aceita `0` (não aplicável), `1` (esquerda), `2` (direita) e `3` (ambas). A classificação prevê códigos para lesões em várias partes e para órgãos ou sistemas. O código de parte, por si só, não informa o lado. [Leiaute S-2210](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/index.html) · [MOS S-1.3, S-2210, seção 9](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/mos-s-1-3-consolidada-ate-a-no-s-1-3-12-2026.pdf)

| Publicação comparada | Códigos | Resultado frente à NT 07/2026 revisada |
|---|---:|---|
| [S-1.1 beta](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/leiautes-esocial-v-1-1-beta/tabelas.html#13) | 45 | Mesmos códigos e descrições |
| [S-1.2, NT 03/2024](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/leiautes-esocial-v-1-2-versao-s-1-2-nt-03-2024/tabelas.html#t_13) | 45 | Mesmos códigos e descrições |
| [S-1.3, NT 04/2025](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-1-3-nt-04-2025/tabelas.html#t_13) | 45 | Mesmos códigos e descrições |
| [S-1.3, NT 07/2026 rev. 20/10/2026](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/tabelas.html#t_13) | 45 | Referência operacional da consulta |
| [S-1.3, NT 08/2026](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-08-2026/tabelas.html#t_13) | 45 | Mesmos códigos e descrições. Primeira implantação indicada para 01/12/2026 |

A comparação extraiu o HTML da tabela de id `13` e cotejou pares código–descrição, após decodificar entidades HTML e consolidar espaços. Para reprodução, ordenar por código e concatenar pares com tabulação entre os campos, LF entre linhas e UTF-8, sem LF no fim. As cinco versões tiveram SHA-256 `a9a723ae07c850e26b4b3e222c92842e00e30f6d57602b77eb25ceadab095be6`. O anexo PDF 2.5, de 2020, foi consultado pontualmente. Nele aparece o rótulo histórico de braço que também ocorre na CAT, com a construção “a o ombro”, enquanto o leiaute atual usa “e o ombro”. O exame pontual do PDF e a igualdade das cinco versões HTML cobrem esses documentos específicos. [Índice da documentação](https://www.gov.br/esocial/pt-br/documentacao-tecnica/documentacao-tecnica) · [Anexo I, eSocial 2.5](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/leiautes-do-esocial-v2-5-anexo-i-tabelas-nt-19-2020.pdf)

## Evidência nos arquivos públicos da CAT

Foram lidos os CSVs dos três ZIPs oficiais do INSS. A coluna `Parte Corpo Atingida` está presente nos três e contém descrições com espaços de preenchimento à direita. Nenhum CSV ou JSON da amostra oferece coluna de código anatômico ou lateralidade. Os rótulos observados tampouco fornecem lado. [Perfil das amostras](perfil-cat.md) · [Catálogo histórico do INSS](https://dadosabertos.inss.gov.br/pt_BR/dataset/inss-comunicacao-de-acidente-de-trabalho-cat) · [Catálogo recente do INSS](https://dadosabertos.inss.gov.br/pt_BR/dataset/comunicacoes-de-acidente-de-trabalho-cat-plano-de-dados-abertos-jun-2023-a-jun-2025)

| Arquivo | Registros | Comprimento observado por valor bruto | Valores distintos | Vazios após remover espaços | Candidato único | Código ambíguo |
|---|---:|---:|---:|---:|---:|---:|
| Mai/2023 | 57.499 | 45 caracteres | 45 | 0 | 57.499 (100,00%) | 0 |
| Dez/2025 | 126 | 20 caracteres | 27 | 0 | 111 (88,10%) | 15 (11,90%) |
| Ago/2026 | 67.583 | 20 caracteres | 42 | 0 | 63.791 (94,39%) | 3.792 (5,61%) |

O teste converteu maiúsculas e minúsculas, removeu diacríticos e tratou pontuação como separador de palavras. Comparou a descrição normalizada e seu prefixo com a Tabela 13. A regra favoreceu o correspondente mais específico quando o próprio valor distinguia a opção mais longa. Três variantes explícitas foram necessárias para braço entre punho e ombro, tronco com partes múltiplas e sistema musculoesquelético. O teste não encontrou valores sem nenhum candidato. Candidato único indica compatibilidade lexical neste conjunto de referência. Os arquivos públicos não fornecem o código original para confirmá-la em cada registro.

| Valor original após remover espaços finais | Códigos candidatos | Dez/2025 | Ago/2026 | Agrupamento amplo viável |
|---|---|---:|---:|---|
| `Membros Superiores,` | `755080000` / `755090000` | 10 | 2.082 | `Superiores` |
| `Membros Inferiores,` | `757080000` / `757090000` | 4 | 1.541 | `Inferiores` |
| `Sistemas e Aparelhos` | `758500000` / `758590000` | 1 | 169 | `Sistemas` |

Os três conflitos decorrem de descrições cujo prefixo compartilhado cabe no espaço disponível, mas cuja distinção fica depois do limite. Para esses casos, há correspondência no nível do grupo, com sub-região e código individual indeterminados. Para dez/2025, os percentuais descrevem apenas o arquivo de 126 registros. A cobertura mensal dessa publicação deve ser investigada antes de comparar a distribuição anatômica ao longo do tempo.

Os JSONs dos três ZIPs reproduzem exatamente as distribuições do CSV para a parte atingida, após retirar espaços finais. Os XMLs de dez/2025 e ago/2026 também reproduzem essas frequências. O XML de mai/2023 falhou na leitura pelo parser padrão, com token inválido na linha 181.098, coluna 56, depois de 6.965 campos anatômicos. CSV e JSON desse arquivo reconciliam 57.499 registros. Nos arquivos recentes, a troca de formato não recupera as descrições que ultrapassam 20 caracteres.

## Dicionário de referência para o mockup

As descrições originais e quantidades abaixo são as do CSV local do AEPS 2025, que agrega o universo com CAT registrada para os três motivos. O AEPS não publica o código nessa tabela. **Textual** significa equivalência após ajuste de caixa e pontuação. **Variante** cobre abreviações, grafias, qualificadores ou provável erro de digitação. Em ambos os casos o código é candidato inferido. A versão de referência é S-1.3 NT 07/2026 rev. 20/10/2026. A lateralidade permanece **indisponível** no AEPS e na CAT pública analisada. [AEPS 2025, tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019) · [CSV do projeto](../../data/aeps_2025_partes_corpo.csv) · [Tabela 13](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/tabelas.html#t_13)

Cada linha contribui para o grupo indicado. Os grupos desenhados constam na coluna de representação. Os grupos fora da silhueta entram no detalhamento tabular e no denominador. As categorias compostas de cabeça e face permanecem no grupo `Cabeca`, com o detalhe indicando a composição ou a falta de especificação. Categorias genéricas de outros grupos permanecem abertas no detalhamento sem distribuição entre formas. [Regras do protótipo](../projeto.md) · [Geometria da silhueta](../../powerbi/silhueta.json)

| Código eSocial candidato | Descrição original AEPS | Grupo | Sub-região proposta | Representação | Correspondência | Com CAT |
|---|---|---|---|---|---|---:|
| `753030000` | Crânio (Inclusive Encéfalo) | `Cabeca` | Crânio | Duas vistas | Textual | 4.030 |
| `753050000` | Ouvido (Externo, Médio, Interno, Audição e Equilíbrio) | `Cabeca` | Ouvido | Duas vistas | Textual | 1.168 |
| `753070100` | Olho (Inclusive Nervo Ótico e Visão) | `Cabeca` | Olho | Duas vistas | Textual | 23.776 |
| `753070300` | Nariz (Inclusive Fossas Nasais, Seios da Face e Olfato) | `Cabeca` | Nariz | Duas vistas | Textual | 3.492 |
| `753070500` | Boca (Inclusive Lábios, Dentes, Língua, Garganta e Paladar) | `Cabeca` | Boca | Duas vistas | Textual | 4.102 |
| `753070700` | Mandíbula (Inclusive Queixo) | `Cabeca` | Mandíbula | Duas vistas | Textual | 1.615 |
| `753070800` | Face, Partes Múltiplas | `Cabeca` | Face, lesão múltipla | Duas vistas | Variante | 14.388 |
| `753080000` | Cabeça, Partes Múltiplas | `Cabeca` | Cabeça, lesão múltipla | Duas vistas | Variante | 13.071 |
| `753090000` | Cabeça, Não informado | `Cabeca` | Cabeça, sem detalhe | Duas vistas | Variante | 21.474 |
| `753510000` | Braço (Entre o Punho e o Ombro) | `Bracos` | Braço, trecho amplo | Duas vistas | Textual | 35.702 |
| `753510200` | Braço (Acima do Cotovelo) | `Bracos` | Braço acima do cotovelo | Duas vistas | Textual | 7.573 |
| `754000000` | Pescoço | `Pescoco` | Pescoço | Duas vistas | Textual | 3.274 |
| `755010400` | Cotovelo | `Bracos` | Cotovelo | Duas vistas | Textual | 7.681 |
| `755010600` | Antebraço (Entre o Punho e o Cotovelo) | `Bracos` | Antebraço | Duas vistas | Textual | 16.817 |
| `755030000` | Punho | `Bracos` | Punho | Duas vistas | Textual | 20.365 |
| `755050000` | Mão (Exceto Punho ou Dedos) | `Maos` | Mão | Duas vistas | Textual | 61.365 |
| `755070000` | Dedo | `Maos` | Dedos da mão | Duas vistas | Textual | 174.803 |
| `755080000` | Membros Superiores, Partes Múltiplas | `Superiores` | Lesão múltipla no grupo | Fora da silhueta | Variante | 16.305 |
| `755090000` | Membros Superiores, Não Informado | `Superiores` | Sem detalhe no grupo | Fora da silhueta | Variante | 9.268 |
| `756020000` | Ombro | `Ombros` | Ombro | Duas vistas | Textual | 25.499 |
| `756030000` | Tórax (Inclusive Órgãos Internos) | `Tronco` | Tórax | Anterior | Textual | 8.861 |
| `756040000` | Dorso (Inclusive Músculos Dorsais, Coluna e Medula Espinhal) | `Dorso` | Costas e coluna | Posterior | Textual | 19.525 |
| `756050000` | Abdome (Inclusive Órgãos Internos) | `Tronco` | Abdome | Anterior | Textual | 3.229 |
| `756060000` | Quadris (Inclusive Pélvis, Órgãos Pélvicos e Nádegas | `Quadris` | Quadril e pelve | Duas vistas | Textual | 9.071 |
| `756070000` | Tronco, Parte Múltiplas | `TroncoGeral` | Lesão múltipla no grupo | Fora da silhueta | Variante | 6.897 |
| `756090000` | Trono, Não Informado | `TroncoGeral` | Sem detalhe no grupo | Fora da silhueta | Variante | 5.648 |
| `757010000` | Perna (Entre o Tornozelo e a Pélvis) | `Pernas` | Perna, trecho amplo | Duas vistas | Textual | 38.046 |
| `757010200` | Coxa | `Pernas` | Coxa | Duas vistas | Textual | 5.144 |
| `757010400` | Joelho | `Joelhos` | Joelho | Duas vistas | Textual | 45.954 |
| `757010600` | Perna (do Tornozelo, Exclusive, ao Joelho, Exclusive) | `Pernas` | Perna abaixo do joelho | Duas vistas | Textual | 27.982 |
| `757030000` | Articulação do Tornozelo | `Pes` | Tornozelo | Duas vistas | Textual | 30.444 |
| `757050000` | Pé (Exceto Artelhos) | `Pes` | Pé | Duas vistas | Textual | 71.182 |
| `757070000` | Artelho | `Pes` | Dedos do pé | Duas vistas | Textual | 4.101 |
| `757080000` | Membros Inferiores, Partes Múltiplas | `Inferiores` | Lesão múltipla no grupo | Fora da silhueta | Variante | 8.771 |
| `757090000` | Membros Inferiores, Não Informado | `Inferiores` | Sem detalhe no grupo | Fora da silhueta | Variante | 9.019 |
| `758000000` | Partes Múltiplas | `Multiplas` | Várias áreas | Fora da silhueta | Variante | 46.991 |
| `758500000` | Sistemas e Aparelhos | `Sistemas` | Sistema sem especificação adicional | Fora da silhueta | Variante | 843 |
| `758520000` | Aparelho Circulatório | `Sistemas` | Circulatório | Fora da silhueta | Textual | 116 |
| `758530000` | Aparelho Respiratório | `Sistemas` | Respiratório | Fora da silhueta | Textual | 2.569 |
| `758540000` | Sistema Nervoso | `Sistemas` | Nervoso | Fora da silhueta | Textual | 8.954 |
| `758550000` | Aparelho Digestivo | `Sistemas` | Digestivo | Fora da silhueta | Textual | 508 |
| `758560000` | Aparelho Gênito-Urinário | `Sistemas` | Gênito-urinário | Fora da silhueta | Textual | 320 |
| `758570000` | Sistema Músculo-Esquelético | `Sistemas` | Musculoesquelético | Fora da silhueta | Variante | 799 |
| `758590000` | Sistemas e Aparelhos, Não Informado | `Sistemas` | Sistema sem detalhe | Fora da silhueta | Variante | 1.135 |
| `759000000` | Localização da lesão, Não Informado | `SemLocal` | Localização não especificada | Fora da silhueta | Variante | 7.420 |

Dos 45 rótulos, **31** têm correspondência textual e **14** exigem interpretação de variante. O exemplo `Trono, Não Informado` foi preservado tal como publicado. O candidato `756090000` decorre da posição e do significado no grupo Tronco e da presença de `Tronco, Nic` na CAT de mai/2023. O rótulo `Ignorado` da tabela oficial se refere aos **108.691** acidentes sem CAT registrada naquela publicação. Ele ficou fora do CSV do mockup e não pode ser associado ao código `759000000`, que representa uma categoria do universo com CAT registrada nessa tabela. [AEPS 2025, tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019)

## Cobertura da silhueta no AEPS 2025

Os 45 rótulos com CAT resultam em **17 grupos**, sendo **11** desenhados e **6** fora da figura. As nove regiões comuns às duas vistas usam a mesma contagem em ambas. Tórax e abdome aparecem na vista anterior, enquanto dorso e coluna aparecem na vista posterior. Formas espelhadas dos membros representam a contagem por região sem inferência de lado. A região `Pernas` tem segmentos superior e inferior com a mesma cor e seleção. O joelho recebe grupo próprio. Esse desenho permite duas vistas sem somar a mesma ocorrência duas vezes. A precisão da forma depende da descrição de origem. [Geometria e chaves no repositório](../../powerbi/silhueta.json) · [Gerador do relatório](../../scripts/gerar_projeto_powerbi.py)

| Motivo | Casos com CAT | Na figura | Fora da figura | Parcela fora da figura |
|---|---:|---:|---:|---:|
| Típico | 597.680 | 541.743 | 55.937 | 9,36% |
| Trajeto | 209.158 | 151.594 | 57.564 | 27,52% |
| Doença do trabalho | 22.459 | 10.397 | 12.062 | 53,71% |
| Total | 829.297 | 703.734 | 125.563 | 15,14% |

O percentual fora da figura usa o total nacional com CAT do mesmo motivo como denominador. As diferenças entre motivos são relevantes para a leitura do mapa. Em doenças do trabalho, mais da metade dos casos permanece fora da silhueta. O mapa acompanhando o detalhamento tabular preserva esse volume sem atribuir artificialmente uma localização corporal específica. Os percentuais são descritivos da publicação preliminar e medem distribuição, sem denominador de exposição. [CSV local](../../data/aeps_2025_partes_corpo.csv)

## Proposta para a próxima fase

| Campo preliminar | Regra recomendada |
|---|---|
| `fonte`, `versao_origem`, `competencia` | Identificar de qual universo, versão e competência veio a descrição. Usar a competência do arquivo como metadado de origem. |
| `codigo_original`, `descricao_original` | Manter os valores de origem. Deixar o código original vazio nas amostras públicas cuja fonte fornece somente descrição. Preservar a grafia original em campo próprio. |
| `descricao_normalizada` | Criar chave técnica com remoção de padding, padronização de caixa, diacríticos e separadores. Conservar as variantes observadas. |
| `codigo_candidato`, `versao_referencia`, `status_correspondencia` | Registrar candidatos e a versão da Tabela 13. Distinguir código informado, equivalência lexical, alias explícito, prefixo único, prefixo ambíguo por grupo e sem correspondência. |
| `regiao_id`, `sub_regiao`, `representacao_visual` | Tratar as chaves hoje usadas no PBIP como proposta de agrupamento. Atribuir somente a região quando os candidatos concordarem no grupo e divergirem no detalhe. Exibir categorias genéricas na tabela. |
| `lateralidade_original`, `status_lateralidade` | Registrar indisponibilidade nas amostras examinadas. Exibir contagens por lado somente se a versão de origem fornecer um campo explícito e a qualidade for avaliada. |
| `regra_id`, `evidencia`, `status_revisao` | Identificar a regra aplicada, a base documental e a decisão de revisão. Congelar a versão do dicionário usada em cada processamento futuro. |

Recomenda-se preservar uma ocorrência no grupo escolhido mesmo quando a descrição indicar lesões múltiplas. Categorias sistêmicas, múltiplas sem localização e localizações desconhecidas devem continuar identificáveis no detalhamento. O protótipo permite sub-regiões no texto da tabela. Usar caminhos separados para sub-regiões dependeria de revisão da proposta visual e de granularidade efetivamente retida nos microdados.

| Data | Descoberta ou proposta | Evidência e impacto | Estado |
|---|---|---|---|
| 29/11/2026 | A Tabela 13 não mudou nas cinco versões HTML cotejadas | 45 pares idênticos de código e descrição. Permite partir da mesma referência nesses recortes. | Validada |
| 29/11/2026 | Truncamento impede distinguir três pares de códigos nos extratos recentes analisados | 15 registros em dez/2025 e 3.792 em ago/2026. A região ampla continua determinável para os três conflitos. | Validada |
| 29/11/2026 | Adotar um dicionário versionado com níveis de confiança e preservar o valor original | A CAT pública da amostra não contém código de parte. O vínculo inferido precisa manter evidência e permitir revisão. | Recomendada |
| 29/11/2026 | Aprovar o mapeamento dos rótulos ambíguos e a hierarquia antes de integrar microdados ao PBIP | As decisões afetam detalhamento, totais por sub-região e comparabilidade entre layouts. | Pendente de aprovação |
