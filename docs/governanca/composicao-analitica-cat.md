# Composição analítica da CAT de 2026

O escopo aprovado para a primeira versão do dashboard é **2026**, com insumos nominais de janeiro a setembro já homologados. O usuário aprovou provisoriamente a composição B para a Fase 3.1, preservando os 845 excedentes residuais. A abrangência dos lotes e o ano de ocorrência são atributos independentes. [Fase 3.1](../relatorios/fases/fase-3-1.md)

## Camadas e unidade de contagem

| Camada | Conteúdo e finalidade |
|---|---|
| Bruta | Nove ZIPs oficiais, intactos. Identidade por recurso e SHA-256. Mantém as versões e o vínculo com o catálogo. |
| Tratada integral | Publicação local reconciliada em nove CSVs, 830.893 registros. Inclui as ocorrências repetidas, datas fora do mês nominal e eventuais ocorrências de anos anteriores. É a evidência para auditoria e reprocessamento. |
| Analítica | Derivação futura de uma versão da camada tratada, com regra de inclusão aprovada, arquivos e hashes explícitos e controles de cobertura. A simulação desta fase gera agregados. |

A unidade em toda a comparação é **Registros de CAT**. A chave técnica identifica uma linha da fonte. Um fingerprint de 27 valores identifica igualdade de conteúdo observado. A identificação de eventos ou trabalhadores únicos exigiria evidência adicional.

## Simulações executadas

| Cenário | Recursos usados | Registros | Elegíveis à silhueta | Sexo útil | Faixa calculável |
|---|---|---:|---:|---:|---:|
| A · integral | Todos os nove recursos inteiros | 830.893 | 698.111 (84,02%) | 791.532 (95,26%) | 793.025 (95,44%) |
| **B · inclusão integral comprovada** | Jan, fev, mar, abr, mai, ago e set, inteiros | **624.852** | **525.070 (84,03%)** | 585.907 (93,77%) | 586.996 (93,94%) |
| C · precedência por dia de emissão | Fatias de todos os nove recursos | 624.142 | 524.565 (84,05%) | 585.197 (93,76%) | 586.286 (93,93%) |

| Cenário | Típico | Trajeto | Doença | Inequívoca | Região ampla | Múltiplas | Sistemas e aparelhos¹ | Sem localização |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 589.015 | 217.601 | 24.277 | 655.738 | 113.714 | 50.502 | 2.869 | 8.070 |
| B | 444.426 | 162.818 | 17.608 | 493.067 | 85.426 | 38.251 | 2.170 | 5.938 |
| C | 444.083 | 162.664 | 17.395 | 492.520 | 85.312 | 38.224 | 2.152 | 5.934 |

¹ Status próprio de classificação. Alguns sistemas específicos têm correspondência inequívoca e continuam fora da figura. O agregado JSON discrimina todas as regiões visuais, recursos utilizados e distribuições de emissão e ocorrência. [Simulação estruturada](../dados/cenarios-cat-2026.json)

**A** preserva o extrato integral. Tem 283 excedentes internos e 206.603 excedentes por presença em mais de um recurso. É a opção de auditoria e serve como denominador de reconciliação da ingestão. As contagens apresentam forte sobreposição em junho e julho por emissão.

**B é a recomendação para o dashboard.** Maio contém todas as 140.513 linhas de junho, e maio e junho contêm todas as 65.528 linhas de julho, com suas multiplicidades. A seleção retira **206.041 linhas** da composição proposta e conserva todos os **624.007 fingerprints distintos** do integral e pelo menos a maior multiplicidade que cada fingerprint tem em um recurso. Preserva 222 excedentes internos nos recursos selecionados e 623 excedentes por presença em mais de um recurso. Os cinco pares residuais são jan–fev (14), fev–mar (16), mar–abr (148), abr–mai (254) e ago–set (191). Os arquivos de junho e julho permanecem acessíveis na camada integral.

**C** atribui cada dia de emissão a um recurso. Prefere o recurso nominal do mês do dia. Na falta dele, usa o lote anterior mais próximo que contém o dia, ou o primeiro posterior elegível. Mantém a fatia inteira do recurso escolhido, inclusive as repetições internas. Emissões sem dia permanecem na composição, fora da regra de precedência. Na simulação, C conserva os mesmos 274 dias observados e zera a presença de fingerprints em vários recursos, mas perde **87 fingerprints** e suas linhas em relação à cobertura de conteúdo do integral. As 710 linhas a menos ante B combinam 623 ocorrências extras entre fontes e 87 linhas sem representação. O risco de perda não compensa a simplificação sem validação adicional da fonte.

A revisão independente localizou as 87 perdas em seis bordas de emissão. Foram três em 01/02, duas em 01/03, 12 em 01/04, 16 em 01/05, 45 em 01/08 e nove em 01/09. O dia continuar presente na série não garante que seus registros tenham sido preservados.

A comparação de multiplicidade usa, por fingerprint, a maior contagem observada em um único recurso. Esse limite é uma referência de preservação de conteúdo, sem inferência de quantos registros deveriam existir no universo da CAT. A recomendação B vale somente para os hashes revalidados. Uma nova versão de qualquer recurso requer repetir a prova de inclusão e reapreciar a seleção. Uma eventual precedência por fatias com prova de inclusão inteira poderia ser reavaliada quando houver documentação do INSS.

## Cobertura temporal e apresentação

| Referência | Uso proposto |
|---|---|
| Competência nominal | Identifica o arquivo. Controla ingestão, versão e procedência. Exemplo observado: o arquivo nominal de maio tem emissões de maio a agosto. |
| Data do acidente | Eixo principal do painel. O ano de ocorrência determina o filtro principal de 2026. |
| Data de emissão | Eixo administrativo secundário. Ajuda a interpretar atrasos e sobreposição. Deve aparecer em uma série claramente rotulada, com papel de data distinto. |
| Datas da fonte | Cadastro e alteração da ficha CKAN, modificação HTTP do objeto e coleta são metadados distintos. Servem para versão e atualização, sem definir mês de acidente. |

| Período | Evidência da janela coletada | Comunicação proposta |
|---|---|---|
| Jan–abr | Há emissões em todos os dias dos meses nominais, com sobreposições parciais nas bordas. | Dispersão diária aparentemente consistente. Completude de ocorrência ainda indeterminada. |
| Mai–jul | Dispersão diária aparente e inclusão integral de junho e julho nos lotes precedentes. | Sinal de sobreposição e da composição aprovada. Jun/jul continuam presentes como datas mesmo se os recursos forem dispensados na camada analítica. |
| Ago–set | Dispersão diária aparente, borda de emissão e piora demográfica. Setembro é a última competência nominal homologada. | Cobertura sujeita a emissões tardias. Aviso separado de qualidade demográfica. |
| Outubro | Os recursos homologados incluem 199 emissões em 01/10 e nove ocorrências em outubro. | Cauda parcial dos arquivos aprovados. Exibir separadamente ou como dado parcial quando selecionado. |
| Novembro e dezembro | Nenhum recurso desses meses pertence à janela homologada. | Fora da publicação, sem indicador de zero. |

Os três cenários contêm registros de ocorrência em 2026, com zero ocorrências anteriores a 2026 nos objetos examinados. Se surgirem datas anteriores em futura competência aprovada, elas permanecem no tratado e podem ficar na camada analítica para auditoria. O filtro padrão de ocorrência do painel as deixa fora do indicador principal. A proposta de abertura é **“2026 · competências homologadas jan–set · ano em cobertura parcial”**, com janeiro a setembro como recorte padrão e outubro identificado à parte. Ajustes de cobertura exigem autorização e validação da competência. Indicadores anuais completos e comparações com 2011–2025 ficam para outra etapa.

## Reproduzir a comparação

```powershell
python scripts/processar_cat.py validar
python scripts/simular_cat_2026.py --saida data/qualidade/cat/simulacao-cenarios-2026.json
```

O simulador confere o manifesto e os hashes brutos/tratados frente à matriz homologada, relê a chave técnica linha a linha, revalida os casos de inclusão e reconcilia as distribuições de emissão. A saída contém agregados, metadados públicos de recursos e o mapa de precedência por dia, sem fingerprints individuais. O comando grava somente a saída operacional especificada ou o JSON documental autorizado. A publicação ativa permanece disponível no mesmo manifesto. [Matrizes da base integral](../dados/matrizes-cat-2026.md) · [Consulta preparada ao INSS](../pesquisas/consulta-inss-cat-2026.md)
