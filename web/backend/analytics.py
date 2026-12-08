"""Contextos de filtro e agregações do primeiro recorte anatômico."""

from time import perf_counter
from typing import Annotated

import duckdb
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr

from .snapshot import SNAPSHOT

MONTHS = (
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro",
)
GROUPS = {
    "Cabeca": "Cabeça", "Pescoco": "Pescoço", "Ombros": "Ombros", "Bracos": "Braços",
    "Maos": "Mãos", "Sistemas": "Sistemas e aparelhos", "Tronco": "Tronco",
    "TroncoGeral": "Tronco (região ampla)", "Dorso": "Dorso", "Quadris": "Quadris",
    "Superiores": "Membros superiores", "Inferiores": "Membros inferiores",
    "Pernas": "Pernas", "Joelhos": "Joelhos", "Pes": "Pés", "Multiplas": "Partes múltiplas",
    "SemLocal": "Sem localização",
}
FilterKey = Annotated[StrictStr, Field(min_length=1, max_length=64)]
Month = Annotated[StrictInt, Field(ge=1, le=9)]


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    months: list[Month] = Field(default_factory=list, max_length=9)
    types: list[FilterKey] = Field(default_factory=list, max_length=3)
    cnae: list[FilterKey] = Field(default_factory=list, max_length=686)
    cbo: list[FilterKey] = Field(default_factory=list, max_length=2214)
    anatomy: list[FilterKey] = Field(default_factory=list, max_length=len(GROUPS))
    ranking_cnae: list[FilterKey] = Field(default_factory=list, max_length=686)


class Option(BaseModel):
    key: str
    label: str


class Metadata(BaseModel):
    snapshot: str
    period: str
    months: list[Option]
    types: list[Option]
    cnae: list[Option]
    cbo: list[Option]
    anatomy: list[Option]


class Indicators(BaseModel):
    total: int | None
    eligible: int | None
    outside: int | None
    coverage: float | None
    general_base: int
    eligible_base: int


class AnatomyRow(BaseModel):
    key: str
    label: str
    total: int
    eligible: int
    overall_share: float | None
    eligible_share: float | None
    rank: int | None


class RankingRow(Option):
    total: int
    rank: int


class Analysis(BaseModel):
    indicators: Indicators
    anatomy: list[AnatomyRow]
    ranking: list[RankingRow]
    query_ms: float


def load_metadata(database: duckdb.DuckDBPyConnection) -> Metadata:
    options = {}
    for field, table in (("types", "DimTipoAcidente"), ("cnae", "DimCNAE"), ("cbo", "DimCBO")):
        rows = database.execute(f"SELECT Chave, Rotulo FROM {table} ORDER BY Chave").fetchall()
        options[field] = [Option(key=key, label=label) for key, label in rows]
    return Metadata(
        snapshot=SNAPSHOT, period="Janeiro a setembro de 2026",
        months=[Option(key=str(index), label=name) for index, name in enumerate(MONTHS, 1)],
        anatomy=[Option(key=key, label=label) for key, label in GROUPS.items()],
        **options,
    )


QUERY = """
WITH context AS MATERIALIZED (
    SELECT n.grupo_anatomico AS grupo, n.regiao_visualizavel = 'sim' AS elegivel,
           a.Chave AS cnae, a.Rotulo AS rotulo,
           (len($anatomy) = 0 OR list_contains($anatomy, n.grupo_anatomico)) AS anatomy_match,
           (len($ranking_cnae) = 0 OR list_contains($ranking_cnae, a.Chave)) AS cnae_match
    FROM FatoCAT AS f
    JOIN calendario AS d ON d.data = f.data_acidente
    JOIN DimAnatomia AS n ON n.Chave = f.chave_anatomica
    JOIN DimTipoAcidente AS t ON t.Chave = f.tipo_acidente_key
    JOIN DimCNAE AS a ON a.Chave = f.cnae_key
    JOIN DimCBO AS o ON o.Chave = f.cbo_key
    WHERE (len($months) = 0 OR list_contains($months, d.mes))
      AND (len($types) = 0 OR list_contains($types, t.Chave))
      AND (len($cnae) = 0 OR list_contains($cnae, a.Chave))
      AND (len($cbo) = 0 OR list_contains($cbo, o.Chave))
),
indicators AS (
    SELECT count(*) FILTER (WHERE cnae_match) AS geral,
           count(*) FILTER (WHERE cnae_match AND elegivel) AS elegiveis,
           count(*) FILTER (WHERE cnae_match AND anatomy_match) AS selecionados,
           count(*) FILTER (WHERE cnae_match AND anatomy_match AND elegivel) AS selecionados_elegiveis
    FROM context
),
anatomy_counts AS (
    SELECT grupo, count(*) AS total, count(*) FILTER (WHERE elegivel) AS eligible
    FROM context WHERE cnae_match
    GROUP BY grupo
),
anatomy_rank AS (
    SELECT *, dense_rank() OVER (ORDER BY total DESC) AS rank
    FROM anatomy_counts
),
rank_counts AS (
    SELECT cnae, rotulo, count(*) AS total
    FROM context WHERE anatomy_match
    GROUP BY cnae, rotulo
),
cnae_rank AS (
    SELECT *, dense_rank() OVER (ORDER BY total DESC) AS rank
    FROM rank_counts
),
visible_cnae AS (
    SELECT * FROM cnae_rank ORDER BY rank, cnae LIMIT 10
)
SELECT
    (SELECT struct_pack(geral := geral, elegiveis := elegiveis, selecionados := selecionados,
                        selecionados_elegiveis := selecionados_elegiveis) FROM indicators),
    (SELECT list(struct_pack(grupo := grupo, total := total, eligible := eligible, rank := rank)
                 ORDER BY rank, grupo) FROM anatomy_rank),
    (SELECT list(struct_pack(key := cnae, label := rotulo, total := total, rank := rank)
                 ORDER BY rank, cnae)
     FROM cnae_rank
     WHERE cnae IN (SELECT cnae FROM visible_cnae) OR list_contains($ranking_cnae, cnae))
"""


def analyse(database: duckdb.DuckDBPyConnection, filters: Filters) -> Analysis:
    start = perf_counter()
    indicators, anatomy, ranking = database.execute(QUERY, filters.model_dump()).fetchone()
    return assemble_analysis(indicators, anatomy, ranking, (perf_counter() - start) * 1000)


def assemble_analysis(indicators: dict, anatomy: list | None, ranking: list | None, query_ms: float) -> Analysis:
    general = indicators["geral"]
    eligible = indicators["elegiveis"]
    selected = indicators["selecionados"]
    selected_eligible = indicators["selecionados_elegiveis"]
    return Analysis(
        indicators=Indicators(
            total=selected or None,
            eligible=selected_eligible if selected else None,
            outside=selected - selected_eligible if selected else None,
            coverage=eligible / general if general else None,
            general_base=general,
            eligible_base=eligible,
        ),
        anatomy=[
            AnatomyRow(
                key=row["grupo"], label=GROUPS[row["grupo"]], total=row["total"],
                eligible=row["eligible"], overall_share=row["total"] / general,
                eligible_share=row["eligible"] / eligible if row["eligible"] else None,
                rank=row["rank"],
            )
            for row in anatomy or []
        ],
        ranking=[RankingRow(**row) for row in ranking or []],
        query_ms=query_ms,
    )
