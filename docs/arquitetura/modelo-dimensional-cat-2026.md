# Modelo dimensional da CAT 2026

`powerbi/CAT 2026.pbip` usa uma estrela de importação independente do projeto de prova de conceito. A fonte da fato é a publicação analítica provisória B. Cada linha representa um registro de CAT publicado, incluindo as repetições residuais.

```mermaid
flowchart LR
  Cal[Calendário] -->|ocorrência ativa| F[Fato CAT]
  Cal -. emissão inativa .-> F
  Ana[Anatomia] --> F
  Tip[Tipo de acidente] --> F
  At[CNAE e CBO] --> F
  Dem[Sexo e faixa etária] --> F
  Les[Natureza e agente] --> F
  Rec[Recurso] --> F
```

| Tabela | Grão e finalidade |
|---|---|
| `FatoCAT` | Uma linha por registro da publicação analítica. Datas e chaves para os recortes. O ordinal de rastreabilidade permanece no CSV. |
| `DimCalendario` | Uma linha por dia. Ano, mês, ano-mês, trimestre e ordenação cronológica. Relação ativa por ocorrência e papel de emissão separado. |
| `DimAnatomia` | Uma linha por combinação anatômica identificada no extrato. Descrição original, grupo, sub-região, classificação e elegibilidade. |
| `DimTipoAcidente`, `DimNaturezaLesao`, `DimAgenteCausador` | Uma linha por categoria publicada ou estado sem dado. |
| `DimCNAE`, `DimCBO` | Uma linha por código textual observado ou estado de qualidade. Hierarquias oficiais ficam condicionadas à validação da referência. |
| `DimSexo`, `DimFaixaEtaria` | Categorias disponíveis, com ausência explícita, sem imputação. |
| `DimRecurso` | Uma linha por recurso da composição. Competência nominal e procedência. |

Os relacionamentos seguem direção única das dimensões para a fato. Datas de ocorrência, datas de emissão e competências nominais permanecem distinguíveis. A geografia cadastral do empregador depende de futura validação. UF de ocorrência, CID-10 e lateralidade ficam fora da importação de apresentação.

## Atualizar em outro computador

Gere ou valide a publicação analítica pelo pipeline Python. Abra `CAT 2026.pbip` no Power BI Desktop, escolha **Transformar dados > Editar parâmetros** e configure `CaminhoPublicacaoCAT` com o caminho absoluto da pasta local `data/analitica/cat`. Em seguida, atualize. O valor depende da máquina. O parâmetro vazio sinaliza que a instalação local ainda precisa ser configurada. A lista de arquivos vem do manifesto dessa publicação e o modelo aplica o esquema explícito do CSV.

O projeto original continua disponível como prova de conceito. A página técnica do novo projeto serve para homologação. As medidas de contagem total, elegíveis e não elegíveis estabelecem a reconciliação inicial para as futuras medidas da silhueta. [Relatório da fase](../relatorios/fases/fase-3-1.md)
