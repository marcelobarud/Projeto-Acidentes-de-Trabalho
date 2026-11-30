# Fase 3.1 — Modelo dimensional da CAT 2026

O escopo aprovado abrange a composição provisória B, com sete recursos e unidade de contagem **Registros de CAT**. Junho e julho estão integralmente representados no lote de maio. Os 845 excedentes residuais permanecem na composição, assim como os 830.893 registros na camada tratada integral. O recorte principal usa a data de ocorrência de janeiro a setembro de 2026. Outubro permanece como cauda parcial.

## Fontes e reprodução

A publicação analítica usa o ponteiro `data/analitica/cat/manifesto.json`. A política `B-2026-v1` fixa a composição homologada e os arquivos da publicação carregada. O Python trata rastreabilidade e integridade antes do consumo. O Power Query lê a publicação aprovada com tipos explícitos. [Contrato de consumo](../../arquitetura/contrato-consumo-cat-2026.md) · [Composição analítica](../../governanca/composicao-analitica-cat.md)

O CSV acrescenta a descrição original da parte do corpo à projeção de 17 colunas. A descrição sustenta a dimensão anatômica e permite investigar o mapeamento com o rótulo publicado. O identificador do recurso e a posição da linha permitem rastrear a origem no arquivo. Dados de nascimento e identificação pessoal ficam fora da projeção.

Os sete CSVs projetados somam **130.402.585 bytes**, ante 430.102.646 bytes no esquema tratado para os mesmos lotes. A redução de aproximadamente 70% é de bytes CSV. O tamanho importado pelo motor é uma medição independente. [Diagrama e procedimento de atualização](../../arquitetura/modelo-dimensional-cat-2026.md)

```powershell
python scripts/publicar_cat_2026.py
```

## Regras analíticas

A fato tem uma linha por registro da publicação. O calendário de ocorrência sustenta o recorte padrão. A emissão tem papel administrativo distinto. A competência nominal descreve a procedência do lote. Os códigos CNAE e CBO permanecem textuais, com ausência e marcador reconhecidos preservados sem impor classificações oficiais sem verificação. Município e UF da sede seguem como candidatos a uma dimensão cadastral futura. UF da ocorrência, CID-10 e lateralidade ficam fora do modelo de apresentação.

A anatomia mantém separadas elegibilidade, correspondência e categoria não representável. O indicador principal terá como denominador todos os registros do contexto. O complementar terá somente os registros elegíveis. A implementação completa das medidas fica para a Fase 3.2. [Diretrizes preliminares de design](../../../DESIGN.md)

## Referência de reconciliação local

| Recorte de ocorrência | Registros de CAT | Elegíveis | Fora da figura |
|---|---:|---:|---:|
| Publicação integral do cenário B, sem filtros | 624.852 | 525.070 | 99.782 |
| Janeiro a setembro de 2026 | 624.843 | 525.062 | 99.781 |
| Cauda parcial de outubro de 2026 | 9 | 8 | 1 |

A leitura de referência verificou os sete CSVs de origem da seleção. Neste conjunto, as datas de acidente são diárias e todas pertencem a 2026. A janela principal deixa nove linhas da cauda parcial fora do seu contexto inicial. O calendário mantém essas datas disponíveis para análise separada.

No recorte integral, o grupo Mãos soma 174.701 registros. O CNAE 8610 soma 56.402, com 21.897 registros sem código CNAE. O CBO 322205 soma 39.898, com seis ocorrências do marcador 000000. O sexo de origem Feminino soma 225.233. Essas são contagens de referência da publicação para validar os filtros dimensionais.

## Estrutura e controles

O projeto independente tem uma fato de 12 campos, dez dimensões e onze relacionamentos de direção única. As duas relações de calendário se distinguem pelo papel da data. As consultas M usam uma origem de pasta e selecionam o manifesto e os sete componentes da versão ativa. As dimensões derivam chaves e categorias do extrato, e a fato importa datas, chaves e o indicador de óbito. O relatório anterior fica disponível como prova de conceito anatômica.

A revisão independente identificou que uma edição do manifesto poderia reduzir silenciosamente a composição. O publicador passou a exigir os sete meses aprovados e seus totais, além de reconciliar a elegibilidade na projeção. O teste reproduz a tentativa de publicação de um subconjunto. A suíte executou 73 testes, com 72 aprovados e um ignorado por depender de links simbólicos no Windows.

## Validação no Power BI Desktop

O Desktop abriu a cópia de validação e apresentou as 11 tabelas. A atualização com a fonte local chegou à avaliação das consultas, mas a carga de `DimAnatomia` foi interrompida com `Container unexpectedly exited (0xC0000142)`, bloqueando outras dez consultas. Uma tentativa anterior com uma versão intermediária deixou alterações pendentes. A execução da carga completa, a conferência do filtro inicial no Desktop e os testes DAX de reconciliação permanecem pendentes. A causa da falha do processo de carga não foi confirmada.

O tempo de uma atualização concluída, o tamanho importado no VertiPaq, a memória da atualização e o desempenho DAX seguem sem medição. O número de bytes registrado nesta fase mede o extrato em disco. A contagem e a configuração das relações, o esquema da projeção, as medidas técnicas e os nove valores de mês no PBIR foram conferidos estruturalmente.

## Próxima fase

A Fase 3.2 deve desenvolver as medidas dos dois denominadores aprovados, validar as comparações de contexto e testar o vínculo entre chaves anatômicas e a futura silhueta. A identidade visual e a geometria dependem de validação com o usuário. As três referências seguem disponíveis no workspace e as diretrizes de navegação, espaçamento e consistência estão registradas no [DESIGN.md](../../../DESIGN.md).

## Governança

A consulta metodológica ao INSS foi protocolada pelo usuário no Informa.BR e aguarda resposta. O desenvolvimento foi autorizado enquanto a resposta estiver pendente. A explicação da sobreposição permanece na documentação. A fonte, o recorte temporal e a unidade de contagem devem estar identificados no relatório.
