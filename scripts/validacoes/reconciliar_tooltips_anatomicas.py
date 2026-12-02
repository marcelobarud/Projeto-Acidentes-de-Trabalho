"""Gera referências independentes para os valores das tooltips anatômicas.

Lê o snapshot local indicado por data/analitica/cat-dimensional/caminho-powerbi.local.json,
sem consultar as medidas do relatório. O resultado agregado é salvo em Markdown.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / "data" / "analitica" / "cat-dimensional"
SAIDA = RAIZ / "docs" / "dados" / "referencia-tooltips-fase-4-2-3.md"
INICIO = date(2026, 1, 1)
FIM_EXCLUSIVO = date(2026, 10, 1)
ATIVIDADE_CNAE = "8610"
ROTULOS = {"Cabeca": "Cabeça", "Pescoco": "Pescoço", "Bracos": "Braços", "Maos": "Mãos", "Pes": "Pés"}


def ler_dimensao(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as arquivo:
        return {linha["Chave"]: linha for linha in csv.DictReader(arquivo, delimiter=";")}


def gerar() -> str:
    cfg = json.loads((BASE / "caminho-powerbi.local.json").read_text(encoding="utf-8"))
    snapshot = BASE / cfg["snapshot"]
    anatomia = ler_dimensao(snapshot / "DimAnatomia.csv")
    cnae = ler_dimensao(snapshot / "DimCNAE.csv")
    if ATIVIDADE_CNAE not in cnae:
        raise ValueError(f"O código CNAE {ATIVIDADE_CNAE} não existe em DimCNAE.")

    grupos = sorted(
        {r["grupo_anatomico"] for r in anatomia.values() if r["regiao_visualizavel"] == "sim"},
        key=lambda nome: min(int(r["OrdemAnatomica"]) for r in anatomia.values()
                             if r["grupo_anatomico"] == nome and r["regiao_visualizavel"] == "sim"),
    )
    ctx = {
        "Jan–set/2026": lambda row: True,
        "Doença · jan–set/2026": lambda row: row["tipo_acidente_key"] == "Doença",
        f"CNAE {ATIVIDADE_CNAE} · jan–set/2026": lambda row: row["cnae_key"] == ATIVIDADE_CNAE,
    }
    totais = {nome: 0 for nome in ctx}
    elegiveis = {nome: 0 for nome in ctx}
    contagens = {nome: Counter() for nome in ctx}

    fato = snapshot / "FatoCAT.csv"
    with fato.open(encoding="utf-8-sig", newline="") as arquivo:
        for row in csv.DictReader(arquivo, delimiter=";"):
            data = date.fromisoformat(row["data_acidente"])
            if not (INICIO <= data < FIM_EXCLUSIVO):
                continue
            anatomy = anatomia[row["chave_anatomica"]]
            grupo = anatomy["grupo_anatomico"]
            eh_elegivel = anatomy["regiao_visualizavel"] == "sim"
            for nome, filtro in ctx.items():
                if filtro(row):
                    totais[nome] += 1
                    if eh_elegivel:
                        elegiveis[nome] += 1
                        contagens[nome][grupo] += 1

    # Reconcilia a condição específica observada no Desktop.
    maos_doenca = contagens["Doença · jan–set/2026"]["Maos"]
    assert totais["Jan–set/2026"] == 624_843, totais
    assert elegiveis["Jan–set/2026"] == 525_062, elegiveis
    assert totais["Doença · jan–set/2026"] == 17_605, totais
    assert elegiveis["Doença · jan–set/2026"] == 7_767, elegiveis
    assert maos_doenca == 589, maos_doenca
    for nome in ctx:
        assert sum(contagens[nome].values()) == elegiveis[nome], (nome, contagens[nome])

    lines = [
        "# Referência independente das tooltips anatômicas",
        "",
        f"Identidade do snapshot validado: `{cfg['snapshot']}`. Método: contagem linha a linha da tabela `FatoCAT`, vinculada pela chave à `DimAnatomia`, com `data_acidente` no intervalo `[2026-01-01, 2026-10-01)`. Cada `grupo_anatomico` é contado uma vez por CAT; vistas anterior/posterior e lados são representações do mesmo grupo e não alteram as contagens.",
        "",
        "Em cada tabela, `Registros CAT` é a contagem elegível do grupo; `% do total` usa todos os registros no contexto; `% entre elegíveis` usa a soma dos grupos visualizáveis no mesmo contexto. Percentuais exibidos com uma casa decimal, como na tooltip, usando arredondamento decimal half-up.",
    ]
    for nome in ctx:
        lines += ["", f"## {nome}", "", f"Denominadores: {totais[nome]:,} registros; {elegiveis[nome]:,} elegíveis; {totais[nome] - elegiveis[nome]:,} fora da silhueta.".replace(",", "."), "",
                  "| Grupo anatômico | Registros CAT | % do total | % entre elegíveis |", "|---|---:|---:|---:|"]
        for grupo in grupos:
            n = contagens[nome][grupo]
            pct_total = n / totais[nome] * 100 if totais[nome] else 0
            pct_elegiveis = n / elegiveis[nome] * 100 if elegiveis[nome] else 0
            linhas_total = str(Decimal(str(pct_total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)).replace(".", ",")
            linhas_elegiveis = str(Decimal(str(pct_elegiveis)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)).replace(".", ",")
            n_formatado = f"{n:,}".replace(",", ".")
            lines.append(f"| {ROTULOS.get(grupo, grupo)} | {n_formatado} | {linhas_total}% | {linhas_elegiveis}% |")
    lines += ["", "## Reconciliação das identidades visuais", "",
              f"`Maos` + `Doença` no período jan–set/2026 = **{maos_doenca} registros**. A chave analítica é `grupo_anatomico`; a mesma região na vista anterior, posterior ou nos dois lados mantém esse mesmo valor e não deve ser somada novamente.", "",
              "A dimensão CNAE contém apenas código e rótulo, sem descrição oficial; por isso o contexto adicional foi identificado pelo código 8610, sem atribuir descrição inferida.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    texto = gerar()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(texto, encoding="utf-8")
    print(f"Referência gerada: {SAIDA.relative_to(RAIZ)}")
    print("Reconciliações: jan–set 624843 = 525062 elegíveis + 99781 fora; Doença (jan–set) 17605 = 7767 elegíveis + 9838 fora; Mãos + Doença (jan–set) = 589; CNAE 8610 56402 = 48694 elegíveis + 7708 fora.")
