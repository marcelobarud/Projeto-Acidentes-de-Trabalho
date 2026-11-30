# Catálogo de medidas DAX — CAT 2026

**Inventário da versão final executada no modelo carregado: 47 medidas.** Expressões, descrições, pastas e formatos foram extraídos do TMDL após a abertura e carga da cópia isolada no Power BI Desktop. “Executada” indica avaliação no motor; “homologada” exige também comparação suficiente com evidência independente e nos contextos indicados. A fase ainda conserva limitações e pendências.

## Inventário e convenções

- Comparação com o HEAD: 4 medidas preservadas, 43 criadas e 0 removidas.
- O grão da `FatoCAT` é um registro da publicação analítica. `COUNTROWS(FatoCAT)` conta registros de CAT e preserva as repetições da composição B; não representa acidentes ou trabalhadores únicos.
- A data do acidente usa a relação ativa do calendário. A emissão usa a relação inativa, ativada por `USERELATIONSHIP`.
- As duas participações anatômicas e a cobertura removem `DimAnatomia` de seus denominadores e mantêm os filtros não anatômicos. Uma seleção deliberada de região afeta o numerador, mas não o denominador. O motor não distingue a origem/intenção da seleção anatômica; interação com visuais será validada na Fase 4.2.
- `% do contexto selecionado` usa `ALLSELECTED()` sem coluna e depende da consulta/interações do relatório. Seu resultado não define sozinho quais filtros são “externos” para toda configuração visual.
- `DIVIDE` retorna BLANK se o denominador for zero ou ausente. Categorias sem linhas também aparecem como BLANK; interpretar isso como contexto sem registro/categoria, nunca como inexistência de acidentes.
- A comparação contra mês anterior exige mês completo em jan–set/2026 e mês anterior completo dentro da janela homologada. Janeiro não tem mês anterior homologado; outubro é parcial. A média exige dois ou mais meses completos e consecutivos nessa janela. O YTD e o acumulado selecionado são medidas distintas; ambos ficam vazios quando não há registros.
- Categorias de ausência, desconhecidas e marcadores permanecem distintas conforme as dimensões. CBO 000000 não conta como código CBO preenchido. Não há imputação demográfica.
- Rankings são densos (`DENSE`) e respeitam o contexto de seleção definido na expressão. A posição observada para uma categoria não mede risco; contagens de CAT não têm denominador de exposição compatível.

## Evidências e estado de homologação

A instância final executou as **47 medidas**. Consultas agregadas e de ranking foram executadas; refresh observado: 26529.2 ms. Tempos das consultas desta rodada variaram de 15.6 a 250.9 ms. São medições locais de uma execução, sem controle de cache nem repetição estatística.

A referência Python independente confirma os recortes principais, elegibilidade e filtros de referência (integral 624.852; elegíveis 525.070; fora 99.782; ocorrência jan–set 624.843; outubro 9; emissão jan–set 624.653; Mãos 174.701; CNAE 8610 56.402; CBO 322205 39.898; Feminino 225.233; CNAE ausente 21.897). Outros resultados abaixo foram observados em DAX; a reconciliação Python específica continua pendente salvo quando identificada expressamente.

Os tempos acima não são um benchmark comparável. O refresh desta cópia foi aproximadamente 26,5 s; a fase anterior mediu outro conjunto e método. Evitar concluir que uma medida isolada causa o tempo do refresh.

## Medidas por grupo

### 01 Gerais

#### `Registros de CAT`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** Nenhuma medida explícita.
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** Não se aplica.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 624.852; jan–set 624.843; outubro 9; série mensal e contexto sem registros também executados.
- **Homologação:** Reconciliação independente e DAX coincidem nos recortes integrais, jan–set, outubro e filtros de referência; contexto vazio retorna BLANK.

```DAX
COUNTROWS(FatoCAT)
```

#### `% do contexto selecionado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** `CALCULATE([Registros de CAT], ALLSELECTED())`.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Participação por tipo: Típico 71,13%; Trajeto 26,06%; Doença 2,82%.
- **Homologação:** Resultado por categoria observado no motor; reconciliação independente dos percentuais e interações finais pendente.

```DAX
DIVIDE([Registros de CAT], CALCULATE([Registros de CAT], ALLSELECTED()))
```

### 99 Validação técnica

#### `Total da publicação homologada`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Remove todos os filtros do modelo.
- **Denominador:** Não se aplica.
- **Limitações:** Referência técnica da publicação, não substitui o total no recorte filtrado.
- **Exemplo de uso:** Usar em cartão/consulta técnica de reconciliação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.852 no contexto integral.
- **Homologação:** Reconciliação de referência confirmada para o total da composição B.

```DAX
CALCULATE([Registros de CAT], REMOVEFILTERS())
```

### 03 Anatomia

#### `Registros elegíveis à silhueta`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 525.070; jan–set 525.062; outubro 8.
- **Homologação:** Agregação independente Python e DAX coincidem nesses recortes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAnatomia[regiao_visualizavel] = TRUE()))
```

#### `Registros não elegíveis à silhueta`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 99.782; jan–set 99.781; outubro 1.
- **Homologação:** Agregação independente Python e DAX coincidem nesses recortes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAnatomia[regiao_visualizavel] = FALSE()))
```

#### `Registros no contexto sem filtro anatômico`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Denominador geral sob Mãos: 624.852; sob Mãos + Feminino: 225.233. No contexto combinado Mãos + Pés, CNAE 8610 e Feminino, total 21.874 e denominador geral 42.844; DAX = Python.
- **Homologação:** A contagem base integral e sexo Feminino têm referência independente; combinações e interações entre visuais ainda precisam de validação.

```DAX
CALCULATE([Registros de CAT], REMOVEFILTERS(DimAnatomia))
```

#### `% da região no contexto geral`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros de CAT]`, `[Registros no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Registros no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Mãos: 27,96% geral; Mãos + Feminino: 26,08%. No contexto combinado Mãos + Pés, CNAE 8610 e Feminino: 21.874/42.844 (51,06% recalculado a partir das contagens).
- **Homologação:** DAX executado nos dois contextos. Recalcular percentuais e validar a origem de filtros deliberados na prototipação.

```DAX
DIVIDE([Registros de CAT], [Registros no contexto sem filtro anatômico])
```

#### `Elegíveis no contexto sem filtro anatômico`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros elegíveis à silhueta]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Denominador elegível sob Mãos: 525.070; sob Mãos + Feminino: 185.246. No contexto Mãos + Pés, CNAE 8610 e Feminino, o denominador elegível é 37.161; DAX = Python.
- **Homologação:** DAX executado nos dois contextos; população-base elegível integral validada independentemente.

```DAX
CALCULATE([Registros elegíveis à silhueta], REMOVEFILTERS(DimAnatomia))
```

#### `% da região entre elegíveis`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros elegíveis à silhueta]`, `[Elegíveis no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Elegíveis no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Mãos: 33,27% entre elegíveis; Mãos + Feminino: 31,70%. No contexto Mãos + Pés, CNAE 8610 e Feminino: 21.874/37.161 (58,86% recalculado a partir das contagens).
- **Homologação:** DAX executado nos dois contextos. Recalcular percentuais e validar a origem de filtros deliberados na prototipação.

```DAX
DIVIDE([Registros elegíveis à silhueta], [Elegíveis no contexto sem filtro anatômico])
```

#### `Cobertura da silhueta`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Elegíveis no contexto sem filtro anatômico]`, `[Registros no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Registros no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 84,03% integral; contexto sem registros retorna BLANK.
- **Homologação:** Contagens elegível e total têm reconciliação independente; o percentual foi observado no motor.

```DAX
DIVIDE([Elegíveis no contexto sem filtro anatômico], [Registros no contexto sem filtro anatômico])
```

#### `Regiões anatômicas representadas`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros elegíveis à silhueta]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 11 grupos com registros no contexto integral.
- **Homologação:** Resultado observado no motor; seleções múltiplas e interações visuais ainda pendentes.

```DAX
COUNTROWS(FILTER(ALLSELECTED(DimAnatomia[grupo_anatomico]), CALCULATE([Registros elegíveis à silhueta]) > 0))
```

#### `Ranking anatômico por registros`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta. A primeira captura agregada mostrou empate artificial (posição 1); após ajuste, validação independente confirmou Mãos 1, Pés 2, Braços 3 e Cabeça 4; reconciliar/atualizar a evidência antiga antes de encerrar a fase.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** A rodada preliminar no JSON registrou posição 1 para todos os grupos sob grupo+ordem. Após a correção da ordenação, a consulta independente na instância final confirmou Mãos 1, Pés 2, Braços 3 e Cabeça 4. Ranking por descrição também executou, com Dedo 1.
- **Homologação:** Correção validada para os grupos e posições citados. Há divergência com a captura preliminar preservada; atualizar evidência/relatório e ampliar validação de demais grupos e interações.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR GrupoEmEscopo = ISINSCOPE(DimAnatomia[grupo_anatomico])
VAR CategoriaEmEscopo = ISINSCOPE(DimAnatomia[parte_corpo_original])
RETURN
IF(
NOT ISBLANK(RegistrosAtuais),
SWITCH(
TRUE(),
CategoriaEmEscopo, RANKX(ALLSELECTED(DimAnatomia), [Registros de CAT], , DESC, DENSE),
GrupoEmEscopo, RANKX(ALLSELECTED(DimAnatomia[grupo_anatomico], DimAnatomia[OrdemAnatomica]), [Registros de CAT], , DESC, DENSE),
BLANK()
)
)
```

### 02 Temporais

#### `Registros pela data de emissão`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.653 emissões de janeiro a setembro.
- **Homologação:** Reconciliação DAX e agregação independente para o papel da data de emissão.

```DAX
CALCULATE([Registros de CAT], USERELATIONSHIP(FatoCAT[data_emissao_cat], DimCalendario[Data]))
```

#### `Registros no acumulado do ano`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Por mês: jan 69.676; fev 139.275; mar 213.438; abr 287.062; mai 362.192; jun 435.385; jul 499.301; ago 566.312; set 624.843; out 624.852. Sem registros retorna BLANK.
- **Homologação:** Executada na cópia final por mês e em contexto sem dados. A série corresponde aos totais mensais observados; comparação independente específica do acumulado não está documentada.

```DAX
VAR RegistrosNoContextoAtual = [Registros de CAT]
VAR DataFinalContexto = MAX(DimCalendario[Data])
VAR DataMaximaDisponivel = CALCULATE(MAX(FatoCAT[data_acidente]), REMOVEFILTERS(DimCalendario))
VAR DataFinalYTD = MIN(DataFinalContexto, DataMaximaDisponivel)
RETURN
IF(
NOT ISBLANK(RegistrosNoContextoAtual) && NOT ISBLANK(DataFinalYTD),
CALCULATE(
[Registros de CAT],
FILTER(
ALL(DimCalendario),
DimCalendario[Data] >= DATE(YEAR(DataFinalYTD), 1, 1)
&& DimCalendario[Data] <= DataFinalYTD
)
)
)
```

#### `Registros acumulados no período selecionado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Série jan–out chega a 624.843 em setembro e 624.852 em outubro; novembro sem dados retorna BLANK.
- **Homologação:** Executada no motor. Seleção descontínua e períodos sem registros também testados; reconciliação independente específica da medida pendente.

```DAX
VAR DataFinal = MAX(DimCalendario[Data])
VAR DatasSelecionadas = ALLSELECTED(DimCalendario)
VAR RegistrosNoContextoAtual = [Registros de CAT]
RETURN
IF(NOT ISBLANK(RegistrosNoContextoAtual), CALCULATE([Registros de CAT], FILTER(DatasSelecionadas, DimCalendario[Data] <= DataFinal)))
```

#### `Registros no período anterior`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro parcial retornam BLANK; fevereiro–setembro comparam com o mês calendário anterior; seleção jan+mar e meses múltiplos sem comparação retornam BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR DatasAtuais = VALUES(DimCalendario[Data])
VAR QuantidadeDias = COUNTROWS(DatasAtuais)
VAR DataInicial = MINX(DatasAtuais, DimCalendario[Data])
VAR DataFinal = MAXX(DatasAtuais, DimCalendario[Data])
VAR MesesNoIntervalo = DATEDIFF(EOMONTH(DataInicial, 0), EOMONTH(DataFinal, 0), MONTH) + 1
VAR MesUnico = MesesNoIntervalo = 1
VAR PeriodoCompleto =
QuantidadeDias > 0
&& MesUnico
&& DataInicial = DATE(YEAR(DataInicial), MONTH(DataInicial), 1)
&& DataFinal = EOMONTH(DataFinal, 0)
&& QuantidadeDias = DATEDIFF(DataInicial, DataFinal, DAY) + 1
&& DISTINCTCOUNT(DimCalendario[AnoMes]) = MesesNoIntervalo
VAR JanelaHomologada = DataInicial >= DATE(2026, 1, 1) && DataFinal <= DATE(2026, 9, 30)
VAR InicioAnterior = EOMONTH(DataInicial, -2) + 1
VAR FimAnterior = EOMONTH(DataInicial, -1)
VAR AnteriorNaJanela = InicioAnterior >= DATE(2026, 1, 1) && FimAnterior <= DATE(2026, 9, 30)
VAR ResultadoAnterior =
IF(
PeriodoCompleto && JanelaHomologada && AnteriorNaJanela,
CALCULATE(
[Registros de CAT],
REMOVEFILTERS(DimCalendario),
DATESBETWEEN(DimCalendario[Data], InicioAnterior, FimAnterior)
)
)
RETURN
IF(NOT ISBLANK(ResultadoAnterior) && ResultadoAnterior > 0, ResultadoAnterior)
```

#### `Variação absoluta contra período anterior`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0;-#,0;-`
- **Dependências:** `[Registros no período anterior]`, `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro retornam BLANK; fevereiro–setembro retornam diferenças; seleção descontínua retorna BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR Anterior = [Registros no período anterior]
VAR Atual = [Registros de CAT]
RETURN IF(NOT ISBLANK(Atual) && NOT ISBLANK(Anterior), Atual - Anterior)
```

#### `Variação percentual contra período anterior`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros no período anterior]`, `[Registros de CAT]`, `[Variação absoluta contra período anterior]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro retornam BLANK; fevereiro–setembro retornam percentuais; seleção descontínua retorna BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR Anterior = [Registros no período anterior]
VAR Atual = [Registros de CAT]
RETURN IF(NOT ISBLANK(Atual) && NOT ISBLANK(Anterior), DIVIDE([Variação absoluta contra período anterior], Anterior))
```

#### `Média mensal em meses completos homologados`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0.0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Jan–set: 69.427 registros por mês.
- **Homologação:** Resultado executado no motor. Verificação independente específica da média e outros intervalos pendente.

```DAX
VAR DatasAtuais = VALUES(DimCalendario[Data])
VAR QuantidadeDias = COUNTROWS(DatasAtuais)
VAR DataInicial = MINX(DatasAtuais, DimCalendario[Data])
VAR DataFinal = MAXX(DatasAtuais, DimCalendario[Data])
VAR MesesNoIntervalo = DATEDIFF(EOMONTH(DataInicial, 0), EOMONTH(DataFinal, 0), MONTH) + 1
VAR PeriodoCompleto =
QuantidadeDias > 0
&& DataInicial = DATE(YEAR(DataInicial), MONTH(DataInicial), 1)
&& DataFinal = EOMONTH(DataFinal, 0)
&& QuantidadeDias = DATEDIFF(DataInicial, DataFinal, DAY) + 1
&& DISTINCTCOUNT(DimCalendario[AnoMes]) = MesesNoIntervalo
VAR JanelaHomologada = DataInicial >= DATE(2026, 1, 1) && DataFinal <= DATE(2026, 9, 30)
RETURN
IF(PeriodoCompleto && JanelaHomologada && MesesNoIntervalo > 1, DIVIDE([Registros de CAT], MesesNoIntervalo))
```

### 10 Qualidade dos dados

#### `Registros com CNAE informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 602.955 no contexto integral.
- **Homologação:** Valor observado no motor; reconciliação independente de preenchimento pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCNAE[SituacaoCodigo] = "Informado"))
```

#### `Registros sem CNAE informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 21.897 no contexto integral.
- **Homologação:** DAX e agregado independente coincidem para CNAE ausente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCNAE[SituacaoCodigo] = "Ausente"))
```

#### `% preenchimento CNAE`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com CNAE informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimCNAE))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 96,4957% no contexto integral.
- **Homologação:** Resultado percentual observado no motor; validação independente específica pendente.

```DAX
DIVIDE([Registros com CNAE informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimCNAE)))
```

#### `Registros com CBO informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.846 no contexto integral.
- **Homologação:** Resultado observado no motor; agregação independente específica de situação CBO pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Código informado"))
```

#### `Registros com marcador CBO 000000`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 6 no contexto integral.
- **Homologação:** Marcador mantido separado; resultado observado no motor, reconciliação independente específica pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Marcador 000000"))
```

#### `Registros sem CBO informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** A consulta retorna BLANK; não há registros na categoria de código ausente no snapshot.
- **Homologação:** Estado vazio observado no motor; não confundir ausência da categoria com zero acidentes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Código ausente"))
```

#### `% preenchimento CBO`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com CBO informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimCBO))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,9990% no contexto integral; marcador 000000 fora do numerador.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
DIVIDE([Registros com CBO informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimCBO)))
```

#### `% preenchimento natureza da lesão`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com natureza da lesão informada]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimNaturezaLesao))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,9990% no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
DIVIDE([Registros com natureza da lesão informada], CALCULATE([Registros de CAT], REMOVEFILTERS(DimNaturezaLesao)))
```

#### `% preenchimento agente causador`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com agente causador informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimAgenteCausador))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,3390% no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
DIVIDE([Registros com agente causador informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimAgenteCausador)))
```

### 06 Demografia

#### `Registros com sexo informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 585.907 no contexto integral.
- **Homologação:** DAX e referência agregada independente coincidem para categorias úteis.

```DAX
CALCULATE(
[Registros de CAT],
KEEPFILTERS(DimSexo[Rotulo] <> "Sem informação"),
KEEPFILTERS(DimSexo[Rotulo] <> "Não Informado"),
KEEPFILTERS(DimSexo[Rotulo] <> "Indeterminado")
)
```

#### `Registros sem valor de sexo`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** BLANK; não há registros na categoria técnica “Sem informação” no contexto integral.
- **Homologação:** Estado vazio observado no motor.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Sem informação"))
```

#### `Registros com sexo Não Informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 37.856 no contexto integral.
- **Homologação:** DAX e referência agregada independente coincidem.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Não Informado"))
```

#### `Registros com sexo Indeterminado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 1.089 no contexto integral.
- **Homologação:** DAX e referência agregada independente coincidem.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Indeterminado"))
```

#### `Registros sem informação útil de sexo`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros sem valor de sexo]`, `[Registros com sexo Não Informado]`, `[Registros com sexo Indeterminado]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 38.945, soma de Sem informação, Não Informado e Indeterminado.
- **Homologação:** Resultado de soma observado no motor; referência Python reporta Não Informado + Indeterminado = 38.945, sem valor técnico de sexo.

```DAX
[Registros sem valor de sexo] + [Registros com sexo Não Informado] + [Registros com sexo Indeterminado]
```

#### `% preenchimento sexo`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com sexo informado]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimSexo))`.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 93,7673% no contexto integral.
- **Homologação:** DAX observado no motor; recalcular o percentual e testar recortes temporais para homologar.

```DAX
DIVIDE([Registros com sexo informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimSexo)))
```

#### `Registros com faixa etária informada`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 586.996 no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimFaixaEtaria[Rotulo] <> "Sem informação"))
```

#### `Registros sem faixa etária informada`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 37.856 no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimFaixaEtaria[Rotulo] = "Sem informação"))
```

#### `% preenchimento faixa etária`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com faixa etária informada]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimFaixaEtaria))`.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 93,9416% no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
DIVIDE([Registros com faixa etária informada], CALCULATE([Registros de CAT], REMOVEFILTERS(DimFaixaEtaria)))
```

### 08 Lesões

#### `Registros com natureza da lesão informada`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.846 no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimNaturezaLesao[Rotulo] <> "Sem informação"))
```

#### `Registros com agente causador informado`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 620.722 no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente específica pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAgenteCausador[Rotulo] <> "Sem informação"))
```

#### `Ranking natureza da lesão por registros`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Lesão Imediata em 1º (103.527); fora do escopo retorna BLANK.
- **Homologação:** Execução no motor; resultado de ranking sem reconciliação independente.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimNaturezaLesao[Rotulo]) || ISINSCOPE(DimNaturezaLesao[natureza_lesao_original])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimNaturezaLesao), [Registros de CAT], , DESC, DENSE))
```

#### `Ranking agente causador por registros`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Motocicleta/Motoneta em 1º (53.564); fora do escopo retorna BLANK.
- **Homologação:** Execução no motor; resultado de ranking sem reconciliação independente.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimAgenteCausador[Rotulo]) || ISINSCOPE(DimAgenteCausador[agente_causador_original])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimAgenteCausador), [Registros de CAT], , DESC, DENSE))
```

### 07 Atividades econômicas

#### `Ranking CNAE por registros`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros do modelo e a seleção de rótulo/código CNAE na expressão.
- **Denominador:** Não se aplica.
- **Limitações:** Ranking por contagens não é risco econômico; empate denso e categoria sem registros requerem interpretação contextual.
- **Exemplo de uso:** Usar por CNAE ou código com filtros temporais e analíticos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 8610 em 1º (56.402); 4711 em 2º (25.419); ausência em 3º (21.897). Seleção de 8610 permitiu comparar 8621 e 8622 em 2º e 3º. Empate mínimo denso: 18 categorias compartilham uma posição. Fora do escopo retorna BLANK.
- **Homologação:** Execução e contextos de seleção/empate testados no motor; os valores de ranking não têm reconciliação Python independente. O rank de ausência deve ser interpretado como categoria.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimCNAE[Rotulo]) || ISINSCOPE(DimCNAE[cnae_codigo])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimCNAE), [Registros de CAT], , DESC, DENSE))
```

### 07 Ocupações

#### `Ranking CBO por registros`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros do modelo e seleção de rótulo/código CBO na expressão.
- **Denominador:** Não se aplica.
- **Limitações:** Ranking por contagens não é risco ocupacional; categorias sem dados podem retornar BLANK.
- **Exemplo de uso:** Usar por código ou rótulo CBO com recorte explícito.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 322205 em 1º (39.898); fora do escopo retorna BLANK.
- **Homologação:** Execução no motor; resultado de ranking sem reconciliação independente.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimCBO[Rotulo]) || ISINSCOPE(DimCBO[cbo_codigo])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimCBO), [Registros de CAT], , DESC, DENSE))
```

### 09 Gravidade

#### `Registros com indicação de óbito`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 2.699 com “Sim” no contexto integral.
- **Homologação:** Resultado observado no motor; conta registros de CAT, não óbitos únicos; reconciliação independente pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(FatoCAT[indicador_obito_acidente] = "Sim"))
```

#### `Registros sem indicação de óbito`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 622.153 com “Não” no contexto integral.
- **Homologação:** Resultado observado no motor; reconciliação independente pendente.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(FatoCAT[indicador_obito_acidente] = "Não"))
```

#### `% de registros com indicação de óbito`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com indicação de óbito]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(FatoCAT[indicador_obito_acidente]))`.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 0,4319% no contexto integral.
- **Homologação:** Resultado observado no motor; não representa mortalidade, risco ou óbitos únicos; reconciliação independente pendente.

```DAX
DIVIDE([Registros com indicação de óbito], CALCULATE([Registros de CAT], REMOVEFILTERS(FatoCAT[indicador_obito_acidente])))
```

### 11 Interface

#### `Unidade de contagem`

- **Finalidade:** Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT.
- **Formato:** `Não definido`
- **Dependências:** Nenhuma medida explícita.
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** Não se aplica.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Texto “Registros de CAT”.
- **Homologação:** Execução textual confirmada no motor.

```DAX
"Registros de CAT"
```

## Pendências de homologação

- Reconciliar de forma independente os percentuais anatômicos, tipos de acidente, preenchimento, demografia, natureza, agente, óbito e resultados de ranking; os valores DAX observados estão detalhados por medida.
- Confirmar na evidência atual a divergência entre a saída preliminar do ranking anatômico grupo+ordem (posição 1 para todos) e a consulta independente posterior (Mãos 1, Pés 2, Braços 3, Cabeça 4); substituir ou identificar claramente a captura preliminar após nova reprodução.
- Testar interações visuais reais, filtros anatômicos deliberados, regiões múltiplas, categorias desconhecidas e filtros combinados na prototipação da Fase 4.2.
- Executar novas amostras temporais, meses parciais, períodos sem linhas, limites do YTD e seleção descontínua; comparar com séries independentes.
- Repetir medições de desempenho em condições controladas antes de usar os tempos locais como base de otimização.

A unidade continua **Registros de CAT**. Ausência de registros na publicação não demonstra inexistência de acidentes; rankings e contagens não expressam risco.
