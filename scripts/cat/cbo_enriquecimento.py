"""Valida a estrutura oficial CBO e prepara uma dimensão candidata separada.

O comando não altera snapshots, dados tratados nem o PBIP. A saída só é criada
quando `--dim-cbo` e `--saida-candidato` são informados explicitamente.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile


ARQUIVOS = {
    "grande_grupo": "CBO2002 - Grande Grupo.csv",
    "subgrupo_principal": "CBO2002 - SubGrupo Principal.csv",
    "subgrupo": "CBO2002 - SubGrupo.csv",
    "familia": "CBO2002 - Familia.csv",
    "ocupacao": "CBO2002 - Ocupacao.csv",
}
HIERARQUIA = (
    ("grande_grupo", 1),
    ("subgrupo_principal", 2),
    ("subgrupo", 3),
    ("familia", 4),
    ("ocupacao", 6),
)
COLUNAS_ADICIONAIS = (
    "StatusCorrespondenciaCBO", "TituloOficialCBO", "CodigoGrandeGrupoCBO",
    "TituloGrandeGrupoCBO", "CodigoSubgrupoPrincipalCBO",
    "TituloSubgrupoPrincipalCBO", "CodigoSubgrupoCBO", "TituloSubgrupoCBO",
    "CodigoFamiliaCBO", "TituloFamiliaCBO",
)
CODIGO_AUSENTE = "§AUSENTE§"


class ErroReferencia(ValueError):
    """Fonte CBO incompleta, ambígua ou incompatível com o esquema esperado."""


def sha256(caminho: Path) -> str:
    digest = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest().upper()


def _ler_membro(zf: zipfile.ZipFile, membro: str) -> dict[str, str]:
    try:
        dados = zf.read(membro).decode("cp1252")
    except KeyError as erro:
        raise ErroReferencia(f"Arquivo ausente na estrutura CBO: {membro}") from erro
    leitor = csv.DictReader(io.StringIO(dados, newline=""), delimiter=";")
    if leitor.fieldnames != ["CODIGO", "TITULO"]:
        raise ErroReferencia(f"Cabeçalho inesperado em {membro}.")
    resultado: dict[str, str] = {}
    duplicados: set[str] = set()
    for linha in leitor:
        codigo = (linha.get("CODIGO") or "").strip()
        titulo = (linha.get("TITULO") or "").strip()
        esperado = next(tamanho for nome, tamanho in HIERARQUIA if ARQUIVOS[nome] == membro)
        if not re.fullmatch(rf"\d{{{esperado}}}", codigo) or not titulo:
            raise ErroReferencia(f"Registro malformado em {membro}.")
        if codigo in resultado:
            duplicados.add(codigo)
        resultado[codigo] = titulo
    if not resultado:
        raise ErroReferencia(f"Arquivo vazio: {membro}.")
    if duplicados:
        raise ErroReferencia(f"Códigos repetidos em {membro}: {len(duplicados)}.")
    return resultado


def carregar_referencia(arquivo_zip: Path) -> tuple[dict[str, dict[str, str]], dict[str, int]]:
    """Lê tabelas hierárquicas da edição publicada, preservando zeros iniciais."""
    with zipfile.ZipFile(arquivo_zip) as zf:
        tabelas = {nome: _ler_membro(zf, membro) for nome, membro in ARQUIVOS.items()}
        # As tabelas restantes são parte do pacote, mas sinônimos/perfis não
        # substituem o título enumerativo oficial da ocupação.
        if not any(nome.lower().endswith(".csv") for nome in zf.namelist()):
            raise ErroReferencia("O ZIP não contém arquivos CSV.")
    _validar_hierarquia(tabelas)
    return tabelas, {nome: len(tabela) for nome, tabela in tabelas.items()}


def _validar_hierarquia(tabelas: dict[str, dict[str, str]]) -> None:
    comprimentos = {"grande_grupo": 1, "subgrupo_principal": 2, "subgrupo": 3, "familia": 4}
    for filho, pai in (("subgrupo_principal", "grande_grupo"), ("subgrupo", "subgrupo_principal"),
                       ("familia", "subgrupo"), ("ocupacao", "familia")):
        tamanho_pai = comprimentos[pai]
        pais = tabelas[pai]
        sem_pai = [codigo for codigo in tabelas[filho] if codigo[:tamanho_pai] not in pais]
        if sem_pai:
            raise ErroReferencia(f"{len(sem_pai)} códigos em {filho} não apontam a código em {pai}.")


def status_codigo(codigo: str, ocupacoes: dict[str, str]) -> str:
    """Classifica sem fuzzy match e mantendo ausência/marcador distintos."""
    codigo = codigo.strip()
    if not codigo or codigo == CODIGO_AUSENTE:
        return "Ausente"
    if codigo == "000000":
        return "Marcador 000000"
    if not re.fullmatch(r"\d{6}", codigo):
        return "Código inválido"
    if codigo not in ocupacoes:
        return "Sem correspondência"
    return "Correspondido"


def registros_enriquecidos(linhas: list[dict[str, str]], tabelas: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    """Cria cópia candidata; todos os campos e rótulos de entrada são preservados."""
    ocupacoes = tabelas["ocupacao"]
    saida = []
    for linha in linhas:
        codigo = (linha.get("cbo_codigo") or "").strip()
        estado = status_codigo(codigo, ocupacoes)
        enriquecido = dict(linha)
        campos = {campo: "" for campo in COLUNAS_ADICIONAIS}
        campos["StatusCorrespondenciaCBO"] = estado
        if estado == "Correspondido":
            nomes_campos = {
                "grande_grupo": "GrandeGrupo",
                "subgrupo_principal": "SubgrupoPrincipal",
                "subgrupo": "Subgrupo",
                "familia": "Familia",
            }
            for nome, tamanho in HIERARQUIA[:-1]:
                chave = codigo[:tamanho]
                campo = nomes_campos[nome]
                campos[f"Codigo{campo}CBO"] = chave
                campos[f"Titulo{campo}CBO"] = tabelas[nome][chave]
            campos["TituloOficialCBO"] = ocupacoes[codigo]
        saida.append({**enriquecido, **campos})
    return saida


def _resumo(linhas: list[dict[str, str]], tabelas: dict[str, dict[str, str]], zip_path: Path) -> dict:
    from collections import Counter

    estados = Counter(status_codigo(linha.get("cbo_codigo", ""), tabelas["ocupacao"]) for linha in linhas)
    total = len(linhas)
    mapeados = estados["Correspondido"]
    return {
        "referencia": {
            "edicao_declarada": "CBO2002",
            "arquivo": "Estrutura CBO (CSV), ZIP oficial MTE",
            "sha256_zip": sha256(zip_path),
            "coletado_em": date.today().isoformat(),
            "versao_vigente_para_cat": "nao_validada",
            "licenca_explicita_na_pagina_de_downloads": "nao_identificada",
            "quantidade_por_nivel": {nome: len(tabela) for nome, tabela in tabelas.items()},
        },
        "dimensao_candidata": {
            "linhas_dimensao": total,
            "percentual_codigos_correspondidos": round(100 * mapeados / total, 4) if total else None,
            "linhas_por_estado": dict(estados),
            "rótulo_origem_preservado": True,
            "correspondencia_aproximada": False,
        },
    }


def _ler_dimensao(caminho: Path) -> list[dict[str, str]]:
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        campos = leitor.fieldnames or []
        obrigatorios = {"cbo_codigo", "Rotulo", "SituacaoCodigo"}
        if not obrigatorios.issubset(campos):
            raise ValueError(f"DimCBO deve conter os campos: {', '.join(sorted(obrigatorios))}.")
        return list(leitor)


def _escrever_candidata(caminho: Path, linhas: list[dict[str, str]]) -> None:
    if caminho.exists():
        raise FileExistsError(f"O destino já existe; não será sobrescrito: {caminho}")
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if not linhas:
        raise ValueError("Dimensão candidata vazia; nada foi gravado.")
    campos = list(linhas[0])
    if any(list(linha) != campos for linha in linhas):
        raise ValueError("Esquema inconsistente nas linhas candidatas.")
    with caminho.open("x", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";", lineterminator="\r\n")
        escritor.writeheader()
        escritor.writerows(linhas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--estrutura-cbo", type=Path, required=True, help="ZIP oficial Estrutura CBO (CSV)")
    parser.add_argument("--dim-cbo", type=Path, help="DimCBO.csv do snapshot de entrada (opcional)")
    parser.add_argument("--saida-candidato", type=Path, help="destino separado para a cópia candidata")
    args = parser.parse_args(argv)
    if bool(args.dim_cbo) != bool(args.saida_candidato):
        parser.error("--dim-cbo e --saida-candidato devem ser usados em conjunto.")
    try:
        tabelas, _ = carregar_referencia(args.estrutura_cbo)
        linhas = _ler_dimensao(args.dim_cbo) if args.dim_cbo else []
        resultado = _resumo(linhas, tabelas, args.estrutura_cbo)
        if args.saida_candidato:
            origem = args.dim_cbo.resolve()
            destino = args.saida_candidato.resolve()
            dados = (Path(__file__).resolve().parents[2] / "data").resolve()
            if destino.is_relative_to(dados):
                raise ValueError("A saída candidata deve ficar fora dos dados ativos.")
            try:
                destino.relative_to(origem.parent)
            except ValueError:
                pass
            else:
                raise ValueError("A saída candidata deve ficar fora da pasta do snapshot de entrada.")
            _escrever_candidata(args.saida_candidato, registros_enriquecidos(linhas, tabelas))
            resultado["saida_candidata"] = str(args.saida_candidato)
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 0
    except (OSError, zipfile.BadZipFile, ErroReferencia, ValueError, csv.Error) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
