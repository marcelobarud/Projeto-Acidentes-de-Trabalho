# Contrato inicial dos microdados CAT do piloto

Contrato `cat-piloto-27-colunas-v1`. Regras `2026-11-29.2`. Aplica-se aos arquivos com a sequência de 27 colunas do piloto de agosto–setembro/2026. O parser compara os cabeçalhos por posição porque os rótulos `CBO`, `CID-10`, `CNAE2.0 Empregador` e `Data Acidente` se repetem. Um leiaute diferente interrompe o processamento.

## Arquivos de saída

O CSV tratado usa UTF-8, delimitador `;`, cabeçalho fixo e uma linha por registro público processado. Datas completas ficam em `AAAA-MM-DD`; datas de mês em `AAAA-MM`; códigos ficam como texto. Campos ausentes reconhecidos são vazios no CSV e seus totais aparecem no relatório de qualidade. Células originalmente pessoais de empregador e nascimento não são reproduzidas. Os valores brutos persistem somente no ZIP original protegido fora do Git. A chave técnica combina SHA-256 do arquivo e posição da linha, sem alegação de identificar CAT, trabalhador ou acidente.

## Mapeamento das 27 colunas da fonte

`P` indica posição de origem iniciando em 1. O campo CNPJ/CEI (P27) e data de nascimento (P24) servem apenas à derivação em memória e não aparecem no CSV tratado. Códigos originais em outros campos são strings. Datas inválidas ficam vazias e geram contadores de qualidade. Categorias inéditas permanecem com o texto publicado e geram contadores de domínio.

| P | Cabeçalho publicado | Saída / tratamento | Significado e uso | Nulos e domínio / limite |
|---:|---|---|---|---|
| 1 | `Agente  Causador  Acidente` | `agente_causador_original`, texto aparado e espaços internos consolidados | Dimensão categórica potencial | Marcadores viram vazio; sem remapeamento nesta versão |
| 2 | `Data Acidente` | `data_acidente_competencia_origem` e campo original correspondente | Referência redundante de ocorrência publicada | Ausente ou inválida sinalizada; confronto com P23 na qualidade; original preservado |
| 3 | `CBO` | `cbo_codigo`, texto aparado | Código da ocupação, preservando zeros | Desconhecidos preservados; validação em classificação oficial pendente |
| 4 | `CBO` | `cbo_descricao`, texto aparado | Rótulo associado à ocupação | Descrições podem estar truncadas e marcadas sem classificação |
| 5 | `CID-10` | `cid10_codigo_bloqueado`, texto aparado | Valor publicado preservado para proveniência | Campo bloqueado para análise nesta fase; vazio em ago/set/2026 |
| 6 | `CID-10` | `cid10_descricao_bloqueada`, texto aparado | Rótulo publicado preservado para proveniência | Campo bloqueado para análise nesta fase |
| 7 | `CNAE2.0 Empregador` | `cnae_codigo` e `cnae_codigo_original` | Código de atividade econômica cadastral | `0000` é marcador observado e torna o campo analítico vazio; o original é mantido para auditoria; outros códigos permanecem textuais com zeros preservados |
| 8 | `CNAE2.0 Empregador` | `cnae_descricao`, texto aparado | Descrição da atividade cadastral | Descrições podem estar truncadas; não confere o código |
| 9 | `Emitente CAT` | `emitente_cat`, texto publicado aparado | Categoria do emitente | Valores fora do conjunto amostrado são preservados |
| 10 | `Espécie do benefício` | `especie_beneficio`, texto publicado aparado | Espécie informada na origem | Não usar `Pa` como código até confirmar domínio oficial |
| 11 | `Filiação Segurado` | `filiacao_segurado`, texto publicado aparado | Categoria de filiação | Categorias desconhecidas são preservadas |
| 12 | `Indica Óbito Acidente` | `indicador_obito_acidente`, texto publicado aparado | Indicador publicado | Preserva `Sim`/`Não`; não significa contagem de óbitos únicos |
| 13 | `Munic Empr` | `municipio_empregador_original`, código e rótulo publicados juntos | Município da sede do empregador segundo glossário | Não é município da ocorrência; valor permanece composto, sem validação cadastral |
| 14 | `Natureza da Lesão` | `natureza_lesao_original`, texto aparado | Dimensão categórica potencial | Categorias desconhecidas preservadas |
| 15 | `Origem de Cadastramento CAT` | `origem_cadastramento_cat`, texto aparado | Origem declarada do cadastro | Marcadores ausentes viram vazio |
| 16 | `Parte Corpo Atingida` | `parte_corpo_original`, grupo, sub-região e status conservador | Classificação anatômica para a futura silhueta | Descrição aparada preservada; `codigo_parte_corpo_original` permanece vazio, pois a fonte não publica o código; `status_lateralidade` registra indisponibilidade |
| 17 | `Sexo` | `sexo_original`, texto aparado | Categoria demográfica publicada | Preserva `Indeterminado` e `Não Informado` e contabiliza-os separadamente na qualidade |
| 18 | `Tipo do Acidente` | `tipo_acidente_original`, texto publicado preservado | Tipos `Típico`, `Trajeto`, `Doença` | Canonização é registrada na qualidade; valores desconhecidos preservados |
| 19 | `UF  Munic.  Acidente` | `uf_ocorrencia_original_bloqueada`, valor original preservado | Campo que a fonte rotula como UF da ocorrência | Bloqueado para análises; não é corrigido nem inferido |
| 20 | `UF Munic. Empregador` | `uf_empregador_sede`, valor publicado | UF da sede do empregador segundo glossário | `Zerado` conta como ausente. Uso cadastral condicionado à validação |
| 21 | `Data  Afastamento` | `data_afastamento` e original correspondente | Data de afastamento publicada | Original mantido para auditar marcadores e valores inválidos; inválidas contabilizadas |
| 22 | `Data Despacho Benefício` | `data_despacho_beneficio` e original correspondente | Data do despacho publicada | Original mantido para auditar marcadores e valores inválidos; inválidas contabilizadas |
| 23 | `Data Acidente` | `data_acidente` e original correspondente | Referência temporal principal planejada para ocorrência | A competência do arquivo não filtra este campo; original preservado e datas inválidas não removem a linha |
| 24 | `Data Nascimento` | Não exportada; usada em memória para `faixa_etaria_na_ocorrencia` | Derivação de faixa etária na data de ocorrência | Data exata nunca entra no CSV; idade fora de 0–110 e ausência de data gera faixa vazia |
| 25 | `Data Emissão CAT` | `data_emissao_cat` e original correspondente | Eixo administrativo independente da ocorrência | Original preservado; data inválida contabilizada; emissão em outro mês é advertência, não exclusão |
| 26 | `Tipo de Empregador` | `tipo_empregador`, categoria publicada | Distingue categoria de identificador do empregador | Domínio observado inclui `Cnpj/Cgc`, `Cpf`, `Nit` e `Ignorado`. O identificador da coluna 27 fica restrito ao ZIP bruto |
| 27 | `CNPJ/CEI Empregador` | Não exportado | Identificador potencialmente pessoal ou empresarial | Mantido somente no arquivo bruto protegido, fora do Git e fora dos relatórios de qualidade |

Os campos técnicos da linha incluem `chave_linha_tecnica`, ID do recurso, hash do ZIP bruto, posição de origem, competência nominal e coleta UTC. Cada linha mantém um único grupo anatômico no máximo. `CID-10` e UF de ocorrência carregam rótulos de bloqueio no CSV tratado. Nenhuma lateralidade é derivada.

## Regra anatômica inicial

As regras conservadoras usam os prefixos observados no vocabulário de 20 caracteres. Apenas correspondências lexicais distinguíveis recebem sub-região. Rótulos como `Cabeça, NIC`, `Membros Superiores,`, `Tronco, NIC` e `Membros Inferiores,` podem receber apenas o grupo amplo. `Partes Múltiplas`, `Sistemas e Aparelhos` e `Localização da Lesão, NIC` permanecem reconhecíveis e fora da silhueta. Rótulo ausente fica sem grupo. Categoria inédita recebe `sem_correspondencia`. Não se traduz a descrição em código eSocial no nível do registro, pois o arquivo não publica esse código e as descrições recentes podem estar truncadas.

## Proveniência e qualidade

A Fase 2.3.1 aplicou este contrato e a mesma versão das regras aos nove lotes nominais de janeiro a setembro de 2026. A auditoria ampliada usa os CSVs brutos e tratados pela proveniência de cada linha. [Matrizes da janela de 2026](matrizes-cat-2026.md)

`processar` recebe a proveniência produzida pela ingestão. O SHA do arquivo e a posição ordinal do registro de origem formam uma chave técnica reprodutível. Hashes transitórios das 27 células originais ordenadas identificam repetições exatas dentro do conteúdo de entrada. A saída preserva todas as linhas válidas do leiaute, mesmo repetidas. Registros com quantidade inesperada de campos abortam o arquivo. A mensagem informa posição ordinal e quantidade de colunas esperada e recebida, sem expor valores. O relatório guarda contadores de campos ausentes, distribuição mensal de P23 e P25, datas inválidas, emissões posteriores à ocorrência, diferenças entre P2 e P23, ocorrências fora da competência, domínios desconhecidos, faixas etárias não calculáveis, cobertura anatômica e repetições. A contagem é **Registros de CAT**.

O módulo aceita o ZIP com exatamente um CSV ou um CSV no leiaute completo de 27 colunas. Usa UTF-8 quando válido e Windows-1252 como fallback, sempre com delimitador `;`. A identificação é pelo conteúdo e cabeçalho, nunca apenas pela extensão do catálogo. A versão inicial registra transparência de códigos, datas, filtros e status, e não converte arquivo republicado silenciosamente.
