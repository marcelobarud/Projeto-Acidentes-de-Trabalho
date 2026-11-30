# Consulta metodológica ao INSS sobre os arquivos CAT de 2026

Minuta pronta para registro pelo solicitante. A pesquisa de 30/11/2026 abrange os nove recursos nominais de janeiro a setembro homologados na Fase 2.3.1. A causa das diferenças entre os arquivos permanece indeterminada.

## Resumo da pesquisa

### Observações verificadas

- A ficha histórica do INSS descreve dados de CAT cadastrados no CATWEB ou provenientes da concessão de benefício por incapacidade acidentário. A ficha mensal do Plano de Dados Abertos cita o SUIBE. O catálogo lista o Comitê de Dados Abertos como autor/mantenedor. A descrição consultada não informa o corte temporal de cada arquivo nem afirma que os arquivos mensais sejam incrementais, cumulativos ou substitutivos.
- O catálogo do Plano de Dados Abertos nomeia os recursos por mês, mas o título/competência nominal não determina sozinho se o mês representa ocorrência, emissão ou data de extração/publicação.
- Nos arquivos examinados, os totais de maio, junho e julho são, respectivamente, 214.049, 140.513 e 65.528 registros. As linhas de junho estão contidas em maio e as de julho estão contidas em junho e maio, considerando os 27 campos publicados e as multiplicidades. Ao retirar do arquivo de maio as linhas cuja emissão ocorreu em maio, a sequência restante coincide com junho. A mesma comparação entre junho e julho mostra que as linhas de emissão posteriores a junho reproduzem o arquivo de julho. O processo de publicação permanece indeterminado.
- Os arquivos de agosto (67.583 registros) e setembro (77.619) não apresentam valores úteis nas duas colunas rotuladas CID-10. Entre janeiro e julho, o preenchimento foi de pelo menos 99,98% para código e 99,65% para descrição. A evidência não identifica se a diferença decorre da origem, da extração, de regra de divulgação ou de mudança de leiaute.
- Em agosto, 3.788 de 67.583 registros não têm simultaneamente sexo útil e nascimento com precisão diária. Em setembro, são 34.002 de 77.619. Esses números descrevem o preenchimento observado nos respectivos lotes.
- O catálogo histórico disponibiliza um dicionário de dados CAT em XLSX. A compatibilidade desse dicionário com todos os campos e versões de 2026 permanece indeterminada.
- A Lei nº 8.213/1991 prevê comunicação até o primeiro dia útil seguinte à ocorrência e, em caso de morte, imediatamente. Na falta de comunicação empresarial, outros legitimados podem formalizar CAT. Portanto, a data de emissão pode diferir da data do evento, e essa regra legal não define, por si só, qual é a população incluída em cada arquivo mensal.

### Hipóteses em aberto

- A inclusão integral de um arquivo em outro pode ser compatível com uma republicação, extração acumulada ou composição com registros de emissões de meses diferentes. Os dados observados não permitem escolher entre essas explicações.
- A ausência de CID-10 em agosto e setembro pode decorrer de uma mudança operacional, de uma extração sem os campos ou de outra regra. Não há evidência para atribuir a mudança a uma causa específica.
- Os recursos disponíveis podem não representar uma contagem completa de acidentes únicos ou trabalhadores únicos: os arquivos não fornecem chave pública validada para identificar esses entes, e o catálogo descreve registros de CAT/SUIBE, com possível coexistência de tipos de comunicação.

### Recomendação

Em 30/11/2026, o serviço federal informa que pedidos LAI devem ser registrados no **Informa.BR**. O Fala.BR permanece para manifestações de ouvidoria. A orientação do SIC do INSS foi atualizada em setembro de 2025 e antecede a mudança de canal. O endereço `comitedadosabertos@inss.gov.br` aparece no catálogo como contato complementar de autoria e manutenção. [Acessar Informa.BR](https://informabr.cgu.gov.br/) · [Orientação federal](https://www.gov.br/pt-br/servicos/acessar-informacoes-de-orgaos-publicos)

## Minuta pronta para registro no Informa.BR

- **Órgão destinatário** — Instituto Nacional do Seguro Social (INSS)
- **Assunto sugerido** — Dados abertos da CAT em 2026
- **Título** — Critérios de publicação e documentação dos recursos mensais de CAT de janeiro a setembro de 2026

> Solicito acesso a documentos, dicionários, notas metodológicas, registros de atualização ou outras informações já existentes no INSS sobre os recursos mensais de Comunicação de Acidente de Trabalho (CAT) de janeiro a setembro de 2026 publicados no Plano de Dados Abertos.
>
> A consulta se refere à interpretação e rastreabilidade dos arquivos públicos. Não solicito microdados adicionais, dados pessoais, identificação de trabalhadores ou empregadores, nem a produção de novo estudo ou cruzamento. Se a documentação já estiver publicada, peço, preferencialmente, o endereço direto e a indicação da versão/data correspondente.
>
> Para os nove recursos identificados no quadro de evidências abaixo, peço esclarecer, com referência à documentação existente:
>
> 1. Qual regra define a competência nominal de cada arquivo? O recorte é determinado pela data da ocorrência, data da emissão da CAT, data de extração, concessão do benefício ou outro critério? Qual a data de corte (“posição em”) de cada extração?
> 2. Os recursos mensais são incrementais, acumulados, substituem versões anteriores ou combinam critérios? Em especial, há registro/documentação de que os arquivos de maio, junho e julho de 2026 sejam cumulativos, complementares, republicações ou substitutivos? Se houver, peço os critérios e as datas de vigência/publicação das versões.
> 3. Existe histórico das versões dos objetos disponibilizados, inclusive do recurso de maio cuja ficha foi criada em 25/06/2026 e cujo `Last-Modified` HTTP observado na coleta foi 22/09/2026? Há arquivo anterior preservado, registro de alterações, hash oficial ou aviso de retificação?
> 4. Qual é o significado operacional de cada linha divulgada: registro de CAT, CAT inicial, reabertura, comunicação de óbito ou registro ligado a concessão de benefício? Há orientação para contagem sem duplicar registros sem identificador público de evento ou trabalhador? Peço os documentos existentes que descrevam inclusão, exclusão, correção e deduplicação.
> 5. O dicionário de dados CAT disponível no catálogo histórico continua válido para as colunas e categorias dos arquivos de 2026? Solicito versão, data, leiaute e glossário vigentes, inclusive definição das duas colunas `CID-10`, do campo `UF Munic. Acidente` e da distinção para os campos cadastrais do empregador.
> 6. Os recursos de agosto e setembro de 2026 foram publicados sem preenchimento útil das colunas `CID-10` (código e descrição), ao contrário dos recursos de janeiro a julho observados. Há nota, regra ou informação já existente sobre essa diferença, sua vigência e se os campos devem ser interpretados como indisponíveis, não coletados ou sujeitos a outra convenção?
> 7. Há documento sobre completude/cobertura dos recursos mensais, população incluída e distinção entre CAT emitida e registros originados de concessão de benefício por incapacidade acidentário? Em caso afirmativo, solicito a referência e as limitações conhecidas.
> 8. Há documentação sobre alterações, exceções ou marcadores de preenchimento de `Sexo` e `Data Nascimento` em agosto e setembro de 2026, incluindo se a diferença reflete a fonte, a extração ou a política de divulgação? Na amostra desses objetos, 3.788 registros de agosto e 34.002 de setembro estão simultaneamente sem sexo útil e sem nascimento com precisão diária. Peço somente documentos ou esclarecimentos disponíveis.
>
> Se algum item não estiver documentado ou não puder ser confirmado com os registros disponíveis, peço que isso seja indicado como tal. Para evitar interpretação indevida, não atribuo causa às sobreposições ou às diferenças de campos observadas nos arquivos.

## Evidência local agregada dos recursos

Os identificadores, URLs, horários e contagens abaixo vêm do [perfil de qualidade homologado](../dados/qualidade-cat-2026.json). “Registros” significa linhas processadas. Os hashes locais identificam os objetos brutos usados. Os horários de janeiro, agosto e setembro registram a incorporação de arquivos locais. Nos outros casos, registram a coleta da URL oficial.

| Competência nominal | ID do recurso no catálogo | Registros | Coleta UTC | `Last-Modified` HTTP observado | SHA-256 bruto | Arquivo oficial |
|---|---|---:|---|---|---|---|
| 2026-01 | `54313c6d-80bf-4946-a546-60843d611832` | 53.595 | 30/11 12:52:48 | não registrado | `fff41a794203d080c748d865ee4967494625b13c74fcf0c1cd712e73ddeb2ed2` | [ZIP de janeiro](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202601.ZIP) |
| 2026-02 | `bd681be7-5883-47ed-a013-c75c513d608a` | 65.622 | 30/11 12:52:50 | 23/03/2026 21:45:17 GMT | `1d03eed3b072efc9794ef8d57f5e088a5585539d4aa0105aa6ed52c6b498184a` | [ZIP de fevereiro](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202602.ZIP) |
| 2026-03 | `fbd90129-4ed8-4ec7-a491-12cb0ccb81db` | 72.021 | 30/11 12:52:51 | 06/05/2026 13:46:03 GMT | `cd5f419d94bcc87f7c8541d5ff6909c8f8a50ecc20d9283a69df9b7119c2bafb` | [ZIP de março](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202603.ZIP) |
| 2026-04 | `797157b8-d845-42f5-9f42-7da683d3db5a` | 74.363 | 30/11 12:52:53 | 27/05/2026 21:20:37 GMT | `f9590576f54bbe4777fa3e797df644efc5b3a6b7155e38301f056ea87bf9db09` | [ZIP de abril](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202604.ZIP) |
| 2026-05 | `3653fbd0-c5e2-44af-823b-178e77d2b0d7` | 214.049 | 30/11 12:52:55 | 22/09/2026 12:50:24 GMT | `62cba6d53c119483637fc0fb197fd16b8543b5fdfe40a6e1431dc5aee0cb08d3` | [ZIP de maio](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202605.zip) |
| 2026-06 | `528dcd04-aad7-4b06-a422-7f5f4767e2c2` | 140.513 | 30/11 12:52:57 | 04/09/2026 21:19:51 GMT | `37ea01a545bed063a65f529d70eff1236582b40c735598c8069ae5cbfdd9690f` | [ZIP de junho](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202606.ZIP) |
| 2026-07 | `ecbb27bf-49b2-4c74-a5ed-39a7cc656796` | 65.528 | 30/11 12:52:59 | 02/09/2026 17:33:59 GMT | `b6425491b0e4cc612b09de1bb714cb9d0e8d2165a558f4aa7d082652a234875b` | [ZIP de julho](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202607.ZIP) |
| 2026-08 | `a180debf-6457-4f2d-83ef-4f26d55a4691` | 67.583 | 30/11 02:46:52 | não registrado | `f514263e65f319c49cb49687308d2387d55aa7c8862b6d7b85b56a36b3d3d5f0` | [ZIP de agosto](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202608.ZIP) |
| 2026-09 | `21f036a2-90e9-42de-bda5-3d43fdb97766` | 77.619 | 30/11 02:46:53 | não registrado | `1768ff164f6c83d91ec05c1fcd4a845ec70ae921c4eeb43a19d287cc905cb016` | [ZIP de setembro](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202609.ZIP) |

O `Last-Modified` observado descreve o objeto da coleta e não documenta seu histórico de versões.

## Fontes oficiais consultadas

| Instituição | Edição/recurso | URL | Data de consulta | Evidência considerada |
|---|---|---|---|---|
| INSS, Portal de Dados Abertos | Conjunto “Comunicação de Acidente de Trabalho — CAT”; metadados consultados em 30/11/2026 | [Ficha do conjunto](https://dadosabertos.inss.gov.br/pt_BR/dataset/inss-comunicacao-de-acidente-de-trabalho-cat) | 30/11/2026 | Descreve dados cadastrados no CATWEB ou associados à concessão de benefício acidentário; lista cobertura Brasil, frequência mensal e Comitê de Dados Abertos como autor/mantenedor; apresenta dicionário CAT como recurso separado. A página reporta atualização do conjunto em junho de 2026. |
| INSS, Plano de Dados Abertos | Catálogo do conjunto mensal jun/2023–dez/2027, ficha consultada em 30/11/2026 | [Ficha atual](https://dadosabertos.inss.gov.br/dataset/comunicacoes-de-acidente-de-trabalho-cat-plano-de-dados-abertos-jun-2023-a-dez-2027) | 30/11/2026 | A ficha lista variáveis e descreve origem no SUIBE; as descrições não definem o corte operacional mensal, a completude nem o caráter incremental/cumulativo. |
| INSS, Portal de Dados Abertos | Dicionário de dados CAT, recurso do catálogo histórico | [Metadados do recurso](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=cc215c1f-76eb-4367-83d0-ea9639542fc7) | 30/11/2026 | Confirma existência do XLSX público; versão aplicável aos lotes mensais de 2026 não confirmada. |
| Presidência da República, Planalto | Lei nº 8.213/1991, texto compilado, art. 22 | [Texto legal](https://www.planalto.gov.br/ccivil_03/leis/l8213compilado.htm) | 30/11/2026 | Prazo de comunicação e legitimados para formalizá-la na falta da empresa; sustenta separar emissão de ocorrência, sem definir o corte dos arquivos publicados. |
| Governo Federal / INSS | Serviço “Cadastrar Comunicação de Acidente de Trabalho”, atualização de 20/08/2026 | [Serviço CAT](https://www.gov.br/pt-br/servicos/registrar-comunicacao-de-acidente-de-trabalho-cat) | 30/11/2026 | Descreve CAT para acidente de trabalho, trajeto e doença ocupacional, responsáveis pela comunicação e exceções quanto a quem pode registrar. |
| CGU / Governo Federal | Serviço “Registrar pedido de acesso à informação na plataforma Informa.BR”, atualizado em 14/07/2026 | [Serviço Informa.BR](https://www.gov.br/pt-br/servicos/acessar-informacoes-de-orgaos-publicos) | 30/11/2026 | Informa que desde 30/06/2026 o Informa.BR é ponto único para consulta a informações públicas e registro de pedidos LAI, com autenticação gov.br. |
| CGU | Página de transição Fala.BR / Informa.BR, consultada em 30/11/2026 | [Fala.BR](https://falabr.cgu.gov.br/web/cidadao/novo-informa-br) | 30/11/2026 | A própria página informa que pedidos LAI passaram ao Informa.BR e que o Fala.BR segue como canal de manifestações de ouvidoria. |
| INSS | Orientação SIC “Como fazer um Pedido de Acesso à Informação”, atualizada em 03/09/2025 | [Página do SIC/INSS](https://www.gov.br/inss/pt-br/acesso-a-informacao/sic-servico-de-informacao-ao-cidadao/como-utilizar) | 30/11/2026 | Ainda instrui usar Fala.BR; é informação oficial do INSS, porém anterior à mudança de plataforma publicada em 2026. A orientação mais recente da CGU/Governo Federal é usada para o canal atual. |

## Limitações e próximos passos

- A consulta não foi registrada e nenhuma autenticação foi realizada. O canal atualmente indicado para um pedido LAI exige autenticação gov.br.
- A pesquisa identificou metadados públicos e evidência local agregada, mas não obteve uma resposta da área responsável sobre a composição ou a completude dos recursos.
- O inventário e o perfil representam recursos e conteúdos observados nas datas de coleta. `Last-Modified`, `metadata_modified`, nome de arquivo e competência são metadados distintos; isoladamente não atestam substituição nem explicam por que linhas se repetem entre arquivos.
- Os registros da minuta são contagens de linhas de arquivos CAT. Não os apresentar como número de acidentes únicos ou trabalhadores únicos.
- Após a resposta oficial, registrar separadamente o texto recebido, anexos, protocolo, data, fonte e o estado de cada esclarecimento; atualizar o relatório de fase somente pelo responsável designado.
