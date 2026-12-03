"""Compara dimensões CAT locais com referências oficiais sem imprimir microdados.

Entrada: snapshot dimensional e cópias locais dos recursos oficiais CBO/IBGE.
Saída: agregados por classificação/competência, com supressão abaixo do limiar.
O script é apenas exploratório: não altera arquivos de dados ou o PBIP.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path


def ler_csv(caminho: Path, *, delimitador: str = ";", encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    with caminho.open(encoding=encoding, newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=delimitador))


def valores_protegidos(grupos: dict[str, int], limiar: int) -> dict[str, int | str]:
    """Aplica supressão primária e complementar a células pequenas."""
    pequenos = {chave for chave, valor in grupos.items() if valor < limiar}
    suprimir = set(pequenos)
    if len(pequenos) == 1 and len(grupos) > 1:
        visiveis = [chave for chave in grupos if chave not in pequenos]
        if visiveis:
            suprimir.add(min(visiveis, key=grupos.__getitem__))
    return {chave: ("suprimido" if chave in suprimir else valor) for chave, valor in grupos.items()}


def faixa_cobertura(numerador: int, denominador: int) -> str:
    """Faixa ampla para evitar reconstrução de contagens CBO por complemento."""
    if denominador <= 0:
        return "sem base"
    percentual = 100 * numerador / denominador
    if percentual > 99.8:
        return ">99,8%"
    if percentual >= 99:
        return "99,0%–99,8%"
    if percentual >= 95:
        return "95,0%–<99,0%"
    return "<95,0%"


def classes_cnae_oficiais(caminho: Path) -> dict[str, str]:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    codigos = {}
    for item in dados:
        codigo = re.sub(r"\D", "", str(item.get("id", "")))
        if len(codigo) == 5:
            codigos[codigo] = str(item.get("descricao", "")).strip()
    return codigos


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True, help="pasta do snapshot dimensional local")
    parser.add_argument("--cbo-csv", type=Path, required=True, help="CSV oficial CBO2002 - Ocupação")
    parser.add_argument("--cnae-json", type=Path, required=True, help="resposta da API oficial IBGE CNAE v2 /classes")
    parser.add_argument("--limiar", type=int, default=20, help="contagens abaixo deste valor são suprimidas (padrão: 20)")
    args = parser.parse_args()
    if args.limiar < 20:
        parser.error("--limiar não pode ser inferior a 20")

    cbo_dim = ler_csv(args.snapshot / "DimCBO.csv")
    cnae_dim = ler_csv(args.snapshot / "DimCNAE.csv")
    fatos = args.snapshot / "FatoCAT.csv"
    linhas_cbo: collections.Counter[str] = collections.Counter()
    linhas_cnae: collections.Counter[str] = collections.Counter()
    comp_cbo: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    comp_cnae: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    with fatos.open(encoding="utf-8-sig", newline="") as arquivo:
        for linha in csv.DictReader(arquivo, delimiter=";"):
            comp = Path(linha["arquivo_origem"]).stem
            cbo_key, cnae_key = linha["cbo_key"], linha["cnae_key"]
            linhas_cbo[cbo_key] += 1
            linhas_cnae[cnae_key] += 1
            comp_cbo[comp][cbo_key] += 1
            comp_cnae[comp][cnae_key] += 1

    oficiais_cbo = ler_csv(args.cbo_csv, encoding="cp1252")
    codigos_cbo = [linha.get("CODIGO", "").strip() for linha in oficiais_cbo]
    titulos_cbo: dict[str, str] = {}
    titulos_divergentes: set[str] = set()
    titulos_por_codigo: dict[str, set[str]] = collections.defaultdict(set)
    for linha in oficiais_cbo:
        codigo = linha.get("CODIGO", "").strip()
        titulo = linha.get("TITULO", "").strip()
        if codigo:
            titulos_por_codigo[codigo].add(titulo)
            titulos_cbo.setdefault(codigo, titulo)
    codigos_cbo_duplicados = {codigo for codigo, n in collections.Counter(codigos_cbo).items() if codigo and n > 1}
    titulos_divergentes = {codigo for codigo, titulos in titulos_por_codigo.items() if len(titulos) > 1}

    classes_cnae = classes_cnae_oficiais(args.cnae_json)
    prefixos_cnae = collections.Counter(codigo[:4] for codigo in classes_cnae)
    cbo_por_chave: dict[str, str] = {}
    cnae_por_chave: dict[str, str] = {}
    codigos_cbo_locais: collections.Counter[str] = collections.Counter()
    for linha in cbo_dim:
        chave, codigo = linha["Chave"], linha.get("cbo_codigo", "").strip()
        cbo_por_chave[chave] = "mapeado" if codigo in titulos_cbo and codigo not in titulos_divergentes else "nao_mapeado"
        if codigo:
            codigos_cbo_locais[codigo] += 1
    for linha in cnae_dim:
        chave, codigo = linha["Chave"], linha.get("cnae_codigo", "").strip()
        if linha.get("SituacaoCodigo") == "Ausente" or not codigo:
            cnae_por_chave[chave] = "ausente"
        else:
            cnae_por_chave[chave] = "mapeado" if len(codigo) == 4 and prefixos_cnae[codigo] == 1 else "nao_mapeado"

    mapa_cbo_local = {linha["Chave"]: linha.get("cbo_codigo", "").strip() for linha in cbo_dim}
    mapa_cnae_local = {linha["Chave"]: linha.get("cnae_codigo", "").strip() for linha in cnae_dim}
    totais_cbo = collections.Counter()
    totais_cnae = collections.Counter()
    for chave, n in linhas_cbo.items():
        totais_cbo[cbo_por_chave.get(chave, "nao_mapeado")] += n
    for chave, n in linhas_cnae.items():
        totais_cnae[cnae_por_chave.get(chave, "nao_mapeado")] += n

    exemplos = []
    for codigo, chave in sorted(
        ((codigo, chave) for chave, codigo in mapa_cbo_local.items() if codigo in titulos_cbo and codigo not in titulos_divergentes),
        key=lambda par: linhas_cbo[par[1]], reverse=True,
    ):
        n = linhas_cbo[chave]
        if n >= args.limiar and len(exemplos) < 5:
            exemplos.append({"codigo": codigo, "titulo_oficial": titulos_cbo[codigo], "registros": n})

    exemplos_cnae = []
    for codigo, chave in sorted(
        ((codigo, chave) for chave, codigo in mapa_cnae_local.items() if len(codigo) == 4 and prefixos_cnae[codigo] == 1),
        key=lambda par: linhas_cnae[par[1]], reverse=True,
    ):
        n = linhas_cnae[chave]
        if n >= args.limiar and len(exemplos_cnae) < 5:
            oficial = next(c for c in classes_cnae if c.startswith(codigo))
            exemplos_cnae.append({"codigo_local": codigo, "codigo_classe_ibge": oficial, "descricao_oficial": classes_cnae[oficial], "registros": n})

    competencia = {}
    for comp in sorted(set(comp_cbo) | set(comp_cnae)):
        c = collections.Counter()
        for chave, n in comp_cbo[comp].items():
            c[cbo_por_chave.get(chave, "nao_mapeado")] += n
        n = collections.Counter()
        for chave, quantidade in comp_cnae[comp].items():
            n[cnae_por_chave.get(chave, "nao_mapeado")] += quantidade
        competencia[comp] = {
            "cbo_faixa_cobertura": faixa_cobertura(c["mapeado"], sum(c.values())),
            "cnae": valores_protegidos({"mapeado": n["mapeado"], "nao_mapeado": n["nao_mapeado"], "ausente": n["ausente"]}, args.limiar),
        }

    base = args.snapshot / "DimCBO.csv"
    tamanho_atual = base.stat().st_size
    titulo_campo = "TituloOficialCBO"
    buffer = __import__("io").StringIO(newline="")
    writer = csv.writer(buffer, delimiter=";", lineterminator="\n")
    campos_cbo = list(cbo_dim[0]) + [titulo_campo] if cbo_dim else [titulo_campo]
    writer.writerow(campos_cbo)
    for linha in cbo_dim:
        codigo = linha.get("cbo_codigo", "").strip()
        titulo = titulos_cbo.get(codigo, "") if codigo not in titulos_divergentes else ""
        writer.writerow([linha.get(campo, "") for campo in campos_cbo[:-1]] + [titulo])
    tamanho_projetado = len(buffer.getvalue().encode("utf-8"))
    bytes_adicionais = max(0, tamanho_projetado - tamanho_atual)

    resultado = {
        "limiar_suprimido": args.limiar,
        "cbo": {
            "codigos_referencia_distintos": len(titulos_cbo),
            "linhas_referencia": len(oficiais_cbo),
            "codigos_referencia_duplicados": len(codigos_cbo_duplicados),
            "codigos_com_titulos_divergentes": len(titulos_divergentes),
            "codigos_locais_repetidos": sum(n > 1 for n in codigos_cbo_locais.values()),
            "faixa_cobertura_registros": faixa_cobertura(totais_cbo["mapeado"], sum(totais_cbo.values())),
            "exemplos": exemplos,
        },
        "cnae": {
            "classes_oficiais": len(classes_cnae),
            "prefixos_4_digitos_com_colisao": sum(n > 1 for n in prefixos_cnae.values()),
            "contagens_registros": dict(totais_cnae),
            "exemplos": exemplos_cnae,
        },
        "por_competencia_nominal": competencia,
        "estimativa_texto_cbo": {
            "dimensao_csv_atual_bytes": tamanho_atual,
            "dimensao_csv_com_titulo_bytes": tamanho_projetado,
            "aumento_aproximado_csv_bytes": bytes_adicionais,
            "percentual_aproximado_sobre_csv_atual": round(100 * bytes_adicionais / tamanho_atual, 2) if tamanho_atual else None,
            "observacao": "estimativa em CSV UTF-8 reserializado; não estima compressão VertiPaq, PBIX nem memória do modelo",
        },
    }

    # CNAE não possui células pequenas neste snapshot; manter supressão pronta para futuras execuções.
    resultado["cnae"]["contagens_registros"] = valores_protegidos(dict(totais_cnae), args.limiar)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
