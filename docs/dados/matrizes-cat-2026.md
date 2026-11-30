# Matrizes de homologação da CAT — janeiro a setembro de 2026

Os indicadores são contagens de **registros de CAT por arquivo**. A competência nominal identifica o lote. As datas de ocorrência e de emissão representam os campos publicados. As distribuições incluem linhas iguais quando elas constam nos arquivos originais. O [relatório estruturado](qualidade-cat-2026.json) contém recursos, hashes, estados dos campos, distribuições e cruzamentos autorizados.

## Reconciliação por competência

| Lote | Brutos | Tratados | Rejeitados | Cabeçalhos descartados | Bloqueantes | Emissão fora do mês¹ | ZIP MB | CSV MB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 53.595 | 53.595 | 0 | 0 | 0 | 17 | 14,20 | 37,17 |
| 2026-02 | 65.622 | 65.622 | 0 | 0 | 0 | 18 | 17,58 | 45,50 |
| 2026-03 | 72.021 | 72.021 | 0 | 0 | 0 | 160 | 19,38 | 49,94 |
| 2026-04 | 74.363 | 74.363 | 0 | 0 | 0 | 270 | 20,00 | 51,55 |
| 2026-05 | 214.049 | 214.049 | 0 | 0 | 0 | 140.513 | 14,93 | 148,64 |
| 2026-06 | 140.513 | 140.513 | 0 | 0 | 0 | 65.528 | 37,87 | 97,50 |
| 2026-07 | 65.528 | 65.528 | 0 | 0 | 0 | 45 | 17,70 | 45,42 |
| 2026-08 | 67.583 | 67.583 | 0 | 0 | 0 | 200 | 16,12 | 45,30 |
| 2026-09 | 77.619 | 77.619 | 0 | 0 | 0 | 199 | 18,16 | 51,99 |

¹ Advertência do pipeline. Campos ausentes, códigos e distribuições são detalhados nos controles de qualidade. Todos os lotes usaram Windows-1252, `;` e os mesmos 27 cabeçalhos posicionais.

## Cobertura temporal

Os períodos abaixo são observados por arquivo. O JSON fornece a distribuição diária de emissão. Nenhuma ocorrência ou emissão do campo principal ficou ausente ou inválida. Não houve emissão datada antes da ocorrência.

| Arquivo | Ocorrência mínima e máxima | Emissão mínima e máxima | Dias de emissão no próprio mês | Ocorrência anterior | Ocorrência posterior | Emissão após ocorrência |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 01/01/2026 – 31/01/2026 | 01/01/2026 – 01/02/2026 | 31 | 0 | 0 | 47.599 |
| 2026-02 | 01/01/2026 – 01/03/2026 | 01/02/2026 – 01/03/2026 | 28 | 12.450 | 1 | 59.328 |
| 2026-03 | 01/01/2026 – 01/04/2026 | 01/03/2026 – 01/04/2026 | 31 | 14.827 | 13 | 65.482 |
| 2026-04 | 01/01/2026 – 01/05/2026 | 01/04/2026 – 02/05/2026 | 30 | 15.559 | 10 | 67.519 |
| 2026-05 | 01/01/2026 – 01/08/2026 | 01/05/2026 – 01/08/2026 | 31 | 19.191 | 120.772 | 194.995 |
| 2026-06 | 01/01/2026 – 01/08/2026 | 01/06/2026 – 01/08/2026 | 30 | 19.741 | 49.693 | 127.978 |
| 2026-07 | 01/01/2026 – 01/08/2026 | 01/07/2026 – 01/08/2026 | 31 | 15.835 | 2 | 59.578 |
| 2026-08 | 01/01/2026 – 01/09/2026 | 01/08/2026 – 01/09/2026 | 31 | 15.700 | 11 | 61.639 |
| 2026-09 | 01/01/2026 – 01/10/2026 | 01/09/2026 – 01/10/2026 | 30 | 19.090 | 9 | 70.748 |

Dos 830.893 pares diários, 76.027 têm emissão no mesmo dia, 545.789 em 1–7 dias, 164.205 em 8–30 dias, 34.472 em 31–90 dias e 10.400 acima de 90 dias. O atraso é observado nas linhas publicadas. Ele considera a sobreposição de maio a julho.

### Competência nominal × mês de ocorrência

| Arquivo | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 53.595 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-02 | 12.450 | 53.171 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-03 | 1.567 | 13.260 | 57.181 | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-04 | 691 | 1.290 | 13.578 | 58.794 | 10 | 0 | 0 | 0 | 0 | 0 |
| 2026-05 | 968 | 1.405 | 2.739 | 14.079 | 74.086 | 71.079 | 49.691 | 2 | 0 | 0 |
| 2026-06 | 534 | 766 | 1.190 | 2.109 | 15.142 | 71.079 | 49.691 | 2 | 0 | 0 |
| 2026-07 | 231 | 330 | 448 | 660 | 1.416 | 12.750 | 49.691 | 2 | 0 | 0 |
| 2026-08 | 185 | 234 | 326 | 392 | 604 | 1.375 | 12.584 | 51.872 | 11 | 0 |
| 2026-09 | 220 | 239 | 338 | 346 | 430 | 739 | 1.641 | 15.137 | 58.520 | 9 |

Um zero indica que não houve ocorrência desse mês dentro daquele arquivo. Todos os nove arquivos esperados estavam disponíveis. As nove competências têm emissões em todos os dias do próprio mês, o que demonstra dispersão diária, sem certificar completude. O arquivo de abril chega a 02/05. O de setembro contém 199 emissões de 01/10 e nove ocorrências de outubro. Outubro está fora da janela aprovada. A ocorrência mais antiga observada é 01/01/2026. O universo anterior a janeiro e a maturação dos registros do fim da janela não foram aferidos.

## Repetições

| Arquivo | Fingerprints com repetição interna | Linhas envolvidas | Excedentes internos |
| --- | --- | --- | --- |
| 2026-01 | 8 | 16 | 8 |
| 2026-02 | 13 | 26 | 13 |
| 2026-03 | 12 | 24 | 12 |
| 2026-04 | 18 | 36 | 18 |
| 2026-05 | 51 | 103 | 52 |
| 2026-06 | 38 | 76 | 38 |
| 2026-07 | 23 | 46 | 23 |
| 2026-08 | 22 | 44 | 22 |
| 2026-09 | 82 | 179 | 97 |

### Sobreposição par a par

A matriz mostra **fingerprints distintos comuns** aos dois arquivos. A diagonal fica sem valor porque repetições internas estão na tabela anterior. O JSON informa também as linhas envolvidas nos dois arquivos e a soma da menor multiplicidade de cada fingerprint. A soma da menor multiplicidade igual ao tamanho do menor lote comprova inclusão integral naquele par.

| Arquivo | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | — | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-02 | 14 | — | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-03 | 0 | 16 | — | 148 | 0 | 0 | 0 | 0 | 0 |
| 2026-04 | 0 | 0 | 148 | — | 254 | 0 | 0 | 0 | 0 |
| 2026-05 | 0 | 0 | 0 | 254 | — | 140.475 | 65.505 | 0 | 0 |
| 2026-06 | 0 | 0 | 0 | 0 | 140.475 | — | 65.505 | 0 | 0 |
| 2026-07 | 0 | 0 | 0 | 0 | 65.505 | 65.505 | — | 0 | 0 |
| 2026-08 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 191 |
| 2026-09 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 191 | — |

| Par | Fingerprints comuns | Linhas envolvidas | Menor multiplicidade somada |
| --- | --- | --- | --- |
| 2026-04 × 2026-05 | 254 | 508 | 254 |
| 2026-05 × 2026-06 | 140.475 | 281.026 | 140.513 |
| 2026-05 × 2026-07 | 65.505 | 131.056 | 65.528 |
| 2026-06 × 2026-07 | 65.505 | 131.056 | 65.528 |
| 2026-08 × 2026-09 | 191 | 382 | 191 |

As repetições se concentram em emissões de 2026-07 (130.989 excedentes), 2026-06 (75.000 excedentes), 2026-09 (288 excedentes). O fingerprint usa SHA-256 dos 27 valores originais decodificados e serializados em ordem. O total global percorre cada fingerprint uma única vez. Linhas envolvidas incluem a primeira aparição. Excedentes contam as aparições seguintes. Distribuições combinadas com células pequenas foram omitidas no JSON documental.

## Qualidade e preenchimento

A matriz usa a porcentagem preenchida após excluir vazios e marcadores. O denominador é a quantidade de linhas do próprio lote. Cada célula reúne valores presentes, inclusive quando fora do domínio. O JSON distingue os estados e traz contagens, limites analíticos e percentuais. O traço marca campo inexistente no layout. O formato dos códigos de CBO e CNAE foi verificado sem validação nas classificações oficiais.

| Campo | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tipo de acidente | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% |
| CBO · código | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% |
| CBO · descrição | 87,00% | 87,06% | 87,00% | 86,64% | 86,68% | 86,68% | 86,46% | 86,51% | 86,45% |
| CNAE · código | 96,52% | 96,32% | 96,55% | 96,62% | 96,53% | 96,44% | 96,30% | 96,35% | 96,49% |
| CNAE · descrição | 96,48% | 96,26% | 96,49% | 96,58% | 96,48% | 96,38% | 96,24% | 96,29% | 96,43% |
| Agente causador | 99,69% | 99,53% | 99,34% | 99,36% | 99,30% | 99,30% | 99,19% | 99,13% | 99,19% |
| Natureza da lesão | 100,00% | 100,00% | 99,99% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% |
| Indicador de óbito | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% |
| CID-10 · código (bloqueado) | 99,99% | 100,00% | 99,98% | 100,00% | 100,00% | 100,00% | 100,00% | 0,00% | 0,00% |
| CID-10 · descrição (bloqueado) | 99,65% | 99,71% | 99,67% | 99,66% | 99,74% | 99,75% | 99,73% | 0,00% | 0,00% |
| UF da ocorrência (bloqueada) | 67,86% | 67,64% | 67,81% | 68,04% | 67,79% | 67,49% | 66,88% | 67,66% | 67,73% |
| UF da sede | 96,44% | 96,24% | 96,47% | 96,56% | 96,44% | 96,35% | 96,19% | 96,25% | 96,38% |
| Município da sede | 99,94% | 99,97% | 99,98% | 99,98% | 99,97% | 99,97% | 99,97% | 99,97% | 99,97% |
| Sexo útil | 99,90% | 99,85% | 99,81% | 99,78% | 99,82% | 99,81% | 99,77% | 94,12% | 56,03% |
| Nascimento com valor | 99,98% | 99,95% | 99,99% | 99,99% | 100,00% | 100,00% | 99,99% | 94,40% | 56,19% |
| Faixa etária calculável | 99,98% | 99,95% | 99,99% | 99,99% | 100,00% | 100,00% | 99,99% | 94,40% | 56,19% |
| Data de despacho | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% |
| Lateralidade | — | — | — | — | — | — | — | — | — |
| Código anatômico | — | — | — | — | — | — | — | — | — |

As duas colunas de CID-10 contêm valores de janeiro a julho e ficam sem preenchimento útil em agosto e setembro. A mudança de preenchimento foi confirmada nos objetos observados, sem evidência sobre a causa. O campo permanece bloqueado. Não houve data de despacho útil na janela. O código CNAE `0000` foi tratado como marcador. O código CBO `000000` apareceu em 10 linhas, seis em maio, três em junho e uma em julho. A matriz o trata como ausência de código útil e o exclui dos grupos de ocupação. O texto original permanece no CSV. Para tipo de empregador, `Ignorado` indica falta de informação na matriz de preenchimento e continua preservado como categoria publicada no CSV. A UF da ocorrência permanece só para auditoria e município/UF do empregador descrevem o cadastro da sede.

O teste de prefixo municipal usado nas fases anteriores encontrou **800.531 concordâncias em 800.531 casos comparáveis** entre o prefixo publicado e a UF da sede. A UF indicada como ocorrência coincidiu com a da sede em apenas **46 de 543.983** casos com ambas no domínio. Esse padrão é recorrente, reforça o bloqueio da geografia de ocorrência e não valida o código municipal completo ou a localização do acidente. [Método anterior](compatibilidade-historica-cat.md#geografia-por-finalidade)

### Cobertura demográfica

| Lote | Sexo útil | Nascimento diário | Faixa calculável |
| --- | --- | --- | --- |
| 2026-01 | 53.539 | 53.586 | 53.586 |
| 2026-02 | 65.522 | 65.588 | 65.588 |
| 2026-03 | 71.886 | 72.013 | 72.013 |
| 2026-04 | 74.202 | 74.355 | 74.355 |
| 2026-05 | 213.657 | 214.042 | 214.042 |
| 2026-06 | 140.246 | 140.507 | 140.507 |
| 2026-07 | 65.379 | 65.522 | 65.522 |
| 2026-08 | 63.608 | 63.795 | 63.795 |
| 2026-09 | 43.493 | 43.617 | 43.617 |

O JSON identifica estados de ausência, precisão e validade sem reproduzir datas de nascimento. Nas associações, o denominador é o grupo analisado. Estratos com uma célula positiva abaixo de 20 ficam suprimidos para evitar reconstrução por complemento. As diferenças aparecem em várias ocupações e atividades. Nas divisões CNAE 86, 47 e 10, por exemplo, a ausência conjunta em setembro foi de 43,90%, 44,32% e 45,65%, ante 5,77%, 6,00% e 5,75% em agosto. As duas competências têm recortes de ocorrência parcialmente coincidentes e a comparação mede associação descritiva.

## Classificação anatômica

| Lote | Inequívoca | Região ampla | Partes múltiplas | Sistemas/aparelhos¹ | Sem localização | Elegíveis | Fora da figura | Cobertura | Classificados fora |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 42.411 | 7.316 | 3.286 | 144 | 438 | 45.356 | 8.239 | 84,63% | 4.371 |
| 2026-02 | 51.913 | 8.935 | 3.967 | 240 | 567 | 55.568 | 10.054 | 84,68% | 5.280 |
| 2026-03 | 56.821 | 9.849 | 4.400 | 251 | 700 | 60.457 | 11.564 | 83,94% | 6.213 |
| 2026-04 | 58.652 | 10.217 | 4.549 | 254 | 691 | 62.367 | 11.996 | 83,87% | 6.502 |
| 2026-05 | 168.982 | 29.415 | 12.753 | 753 | 2.146 | 179.992 | 34.057 | 84,09% | 18.405 |
| 2026-06 | 110.886 | 19.317 | 8.366 | 481 | 1.463 | 117.985 | 22.528 | 83,97% | 12.218 |
| 2026-07 | 51.785 | 8.971 | 3.885 | 218 | 669 | 55.056 | 10.472 | 84,02% | 5.700 |
| 2026-08 | 53.310 | 9.153 | 4.252 | 239 | 629 | 56.620 | 10.963 | 83,78% | 5.843 |
| 2026-09 | 60.978 | 10.541 | 5.044 | 289 | 767 | 64.710 | 12.909 | 83,37% | 6.809 |
| Jan–set | 655.738 | 113.714 | 50.502 | 2.869 | 8.070 | 698.111 | 132.782 | 84,02% | 71.341 |

¹ Status anatômico. O grupo `Sistemas` também inclui descrições específicas com correspondência inequívoca. Os estados ambíguo, sem correspondência e ausente não ocorreram após aplicação das regras observadas. As descrições que só permitem região ampla não ganharam código ou sub-região específica.

Dos 71.341 classificados fora da figura, 14.659 são correspondências inequívocas em `Sistemas`. Os outros 56.682 são classificações amplas em `Superiores` (25.668), `Inferiores` (18.505) e `TroncoGeral` (12.509). As demais exclusões visuais são partes múltiplas (50.502), sistemas/aparelhos no status próprio (2.869) e lesões sem localização (8.070).

Os rótulos genéricos explícitos `Cabeca, Nic` e `Tronco, Nic` somam 21.596 e 5.701 registros, respectivamente, dentro de região ampla. Os rótulos truncados de membros podem ocultar tanto partes múltiplas quanto localização não informada no grupo. Eles continuam classificados apenas no nível amplo. O JSON apresenta as contagens de cada rótulo divulgado por competência.

### Elegibilidade por motivo

| Lote | Típico | Trajeto | Doença do trabalho |
| --- | --- | --- | --- |
| 2026-01 | 36.056 / 40.071 (89,98%) | 9.019 / 12.805 (70,43%) | 281 / 719 (39,08%) |
| 2026-02 | 43.070 / 47.639 (90,41%) | 11.911 / 16.626 (71,64%) | 587 / 1.357 (43,26%) |
| 2026-03 | 46.493 / 51.627 (90,06%) | 13.144 / 18.452 (71,23%) | 820 / 1.942 (42,22%) |
| 2026-04 | 47.635 / 52.864 (90,11%) | 13.861 / 19.455 (71,25%) | 871 / 2.044 (42,61%) |
| 2026-05 | 136.089 / 150.609 (90,36%) | 40.997 / 56.877 (72,08%) | 2.906 / 6.563 (44,28%) |
| 2026-06 | 89.002 / 98.636 (90,23%) | 27.022 / 37.464 (72,13%) | 1.961 / 4.413 (44,44%) |
| 2026-07 | 41.521 / 45.953 (90,36%) | 12.543 / 17.319 (72,42%) | 992 / 2.256 (43,97%) |
| 2026-08 | 42.801 / 47.477 (90,15%) | 12.708 / 17.706 (71,77%) | 1.111 / 2.400 (46,29%) |
| 2026-09 | 48.538 / 54.139 (89,65%) | 14.979 / 20.897 (71,68%) | 1.193 / 2.583 (46,19%) |
| Jan–set | 531.205 / 589.015 (90,19%) | 156.184 / 217.601 (71,78%) | 10.722 / 24.277 (44,17%) |

| Distribuição visual por região | Típico | Trajeto | Doença do trabalho |
| --- | --- | --- | --- |
| Braços | 56.936 | 26.925 | 1.840 |
| Cabeça | 69.573 | 13.178 | 3.048 |
| Dorso | 15.029 | 3.764 | 1.890 |
| Joelhos | 28.264 | 19.100 | 400 |
| Mãos | 215.595 | 15.570 | 806 |
| Ombros | 13.413 | 10.740 | 1.665 |
| Pernas | 40.441 | 29.491 | 187 |
| Pés | 76.018 | 28.629 | 310 |
| Pescoço | 2.304 | 1.254 | 86 |
| Quadris | 5.861 | 3.230 | 166 |
| Tronco | 7.771 | 4.303 | 324 |

Mãos concentram os registros visuais típicos (215.595). No trajeto, pernas (29.491), pés (28.629) e braços (26.925) concentram as maiores contagens. Doença tem a menor elegibilidade em todos os lotes e maior peso relativo de sistemas e lesões sem localização. Por regra de visualização, as partes múltiplas são mais frequentes no trajeto entre os excluídos (32.864). Na janela, 8.907 registros de doença têm correspondência inequívoca em grupo não desenhado. A estabilidade dessas proporções descreve os arquivos analisados, que compartilham linhas entre competências.
