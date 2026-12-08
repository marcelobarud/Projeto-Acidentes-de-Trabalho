"""Agregados da proposta integrada, com contexto de seleção por visual."""

from time import perf_counter
from typing import Literal

import duckdb
from pydantic import Field

from .analytics import Analysis, FilterKey, Filters, Metadata, Option, RankingRow, assemble_analysis

UF = Literal["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT",
             "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
             "§AUSENTE§", "§SEM_CORRESPONDENCIA§"]


class PremiumFilters(Filters):
    ufs: list[UF] = Field(default_factory=list, max_length=29)
    chart_types: list[FilterKey] = Field(default_factory=list, max_length=3)
    ranking_cbo: list[FilterKey] = Field(default_factory=list, max_length=2214)


class Count(Option):
    total: int


class PremiumAnalysis(Analysis):
    uf: list[Count]
    geographic_base: int
    cnae_base: int
    cbo_base: int
    months: list[Count]
    types: list[Count]
    occupation: list[RankingRow]
    age: list[Count]
    sex: list[Count]


CNAE_LABEL = """coalesce(nullif(trim(a.descricao_classe_ibge), ''),
    CASE WHEN a.resultado = 'sem_correspondencia' THEN a.Rotulo || ' · Sem correspondência'
         ELSE a.Rotulo END)"""
CBO_LABEL = """coalesce(nullif(trim(o.TituloOficialCBO), ''),
    CASE WHEN o.StatusCorrespondenciaCBO = 'Sem correspondência'
         THEN o.Rotulo || ' · ' || o.StatusCorrespondenciaCBO ELSE o.Rotulo END)"""


def load_premium_metadata(database: duckdb.DuckDBPyConnection, metadata: Metadata) -> Metadata:
    cnae = database.execute(f"SELECT a.Chave, {CNAE_LABEL} FROM DimCNAE a ORDER BY a.Chave").fetchall()
    cbo = database.execute(f"SELECT o.Chave, {CBO_LABEL} FROM DimCBO o ORDER BY o.Chave").fetchall()
    return metadata.model_copy(update={
        "cnae": [Option(key=key, label=label) for key, label in cnae],
        "cbo": [Option(key=key, label=label) for key, label in cbo],
    })


QUERY = f"""
WITH base AS (
    SELECT d.mes, t.Chave AS tipo, n.grupo_anatomico AS grupo,
           n.regiao_visualizavel = 'sim' AS elegivel,
           a.Chave AS cnae, {CNAE_LABEL} AS atividade,
           o.Chave AS cbo, {CBO_LABEL} AS ocupacao,
           coalesce(g.SiglaUF, g.Chave) AS uf, g.NomeUFOficial AS estado,
           s.Chave AS sexo, s.Rotulo AS sexo_label,
           i.Chave AS idade, i.Rotulo AS idade_label,
           (len($anatomy) = 0 OR list_contains($anatomy, n.grupo_anatomico)) AS anat,
           (len($ranking_cnae) = 0 OR list_contains($ranking_cnae, a.Chave)) AS ativ,
           (len($ranking_cbo) = 0 OR list_contains($ranking_cbo, o.Chave)) AS ocup,
           (len($ufs) = 0 OR list_contains($ufs, coalesce(g.SiglaUF, g.Chave))) AS geo,
           (len($chart_types) = 0 OR list_contains($chart_types, t.Chave)) AS tip
    FROM FatoCAT f
    JOIN calendario d ON d.data = f.data_acidente
    JOIN DimAnatomia n ON n.Chave = f.chave_anatomica
    JOIN DimTipoAcidente t ON t.Chave = f.tipo_acidente_key
    JOIN DimCNAE a ON a.Chave = f.cnae_key
    JOIN DimCBO o ON o.Chave = f.cbo_key
    JOIN DimUFEmpregador g ON g.Chave = f.uf_empregador_key
    JOIN DimSexo s ON s.Chave = f.sexo_key
    JOIN DimFaixaEtaria i ON i.Chave = f.faixa_etaria_key
    WHERE (len($months) = 0 OR list_contains($months, d.mes))
      AND (len($types) = 0 OR list_contains($types, t.Chave))
      AND (len($cnae) = 0 OR list_contains($cnae, a.Chave))
      AND (len($cbo) = 0 OR list_contains($cbo, o.Chave))
), flags AS MATERIALIZED (
    SELECT *, ativ AND ocup AND geo AND tip AS non_anatomy,
              anat AND ativ AND ocup AND geo AND tip AS current_slice
    FROM base
), indicators AS (
    SELECT count(*) FILTER (WHERE non_anatomy) AS geral,
           count(*) FILTER (WHERE non_anatomy AND elegivel) AS elegiveis,
           count(*) FILTER (WHERE current_slice) AS selecionados,
           count(*) FILTER (WHERE current_slice AND elegivel) AS selecionados_elegiveis,
           count(*) FILTER (WHERE anat AND ativ AND ocup AND tip) AS geographic_base,
           count(*) FILTER (WHERE anat AND ocup AND geo AND tip) AS cnae_base,
           count(*) FILTER (WHERE anat AND ativ AND geo AND tip) AS cbo_base
    FROM flags
), anatomy AS (
    SELECT grupo, count(*) AS total, count(*) FILTER (WHERE elegivel) AS eligible,
           dense_rank() OVER (ORDER BY count(*) DESC) AS rank
    FROM flags WHERE non_anatomy GROUP BY grupo
), rankings AS (
    SELECT 'cnae' AS domain, cnae AS key, atividade AS label, count(*) AS total
    FROM flags WHERE anat AND ocup AND geo AND tip GROUP BY cnae, atividade
    UNION ALL
    SELECT 'cbo', cbo, ocupacao, count(*) FROM flags WHERE anat AND ativ AND geo AND tip GROUP BY cbo, ocupacao
), ranked AS (
    SELECT *, dense_rank() OVER (PARTITION BY domain ORDER BY total DESC) AS rank
    FROM rankings
    QUALIFY row_number() OVER (PARTITION BY domain ORDER BY total DESC, key) <= 10
         OR (domain = 'cnae' AND list_contains($ranking_cnae, key))
         OR (domain = 'cbo' AND list_contains($ranking_cbo, key))
), facets AS (
    SELECT 'uf' AS domain, uf AS key, estado AS label, count(*) AS total
    FROM flags WHERE anat AND ativ AND ocup AND tip GROUP BY uf, estado
    UNION ALL
    SELECT 'types', tipo, tipo, count(*) FROM flags WHERE anat AND ativ AND ocup AND geo GROUP BY tipo
    UNION ALL
    SELECT 'months', mes::VARCHAR, mes::VARCHAR, count(*) FROM flags WHERE current_slice GROUP BY mes
    UNION ALL
    SELECT 'age', idade, idade_label, count(*) FROM flags WHERE current_slice GROUP BY idade, idade_label
    UNION ALL
    SELECT 'sex', sexo, sexo_label, count(*) FROM flags WHERE current_slice GROUP BY sexo, sexo_label
)
SELECT (SELECT struct_pack(geral := geral, elegiveis := elegiveis, selecionados := selecionados,
                           selecionados_elegiveis := selecionados_elegiveis, geographic_base := geographic_base,
                           cnae_base := cnae_base, cbo_base := cbo_base)
        FROM indicators),
       (SELECT list(struct_pack(grupo := grupo, total := total, eligible := eligible, rank := rank)
                    ORDER BY rank, grupo) FROM anatomy),
       (SELECT list(struct_pack(domain := domain, key := key, label := label, total := total, rank := rank)
                    ORDER BY rank, key) FROM ranked),
       (SELECT list(struct_pack(domain := domain, key := key, label := label, total := total)
                    ORDER BY total DESC, key) FROM facets)
"""


def analyse_premium(database: duckdb.DuckDBPyConnection, filters: PremiumFilters) -> PremiumAnalysis:
    start = perf_counter()
    indicators, anatomy, ranked, facets = database.execute(QUERY, filters.model_dump()).fetchone()
    time_ms = (perf_counter() - start) * 1000
    rankings: dict[str, list] = {"cnae": [], "cbo": []}
    counts: dict[str, list] = {key: [] for key in ("uf", "months", "types", "age", "sex")}
    for row in ranked or []:
        rankings[row.pop("domain")].append(row)
    for row in facets or []:
        counts[row.pop("domain")].append(row)
    analysis = assemble_analysis(indicators, anatomy, rankings["cnae"], time_ms)
    return PremiumAnalysis(**analysis.model_dump(), occupation=rankings["cbo"],
                           geographic_base=indicators["geographic_base"],
                           cnae_base=indicators["cnae_base"], cbo_base=indicators["cbo_base"], **counts)
