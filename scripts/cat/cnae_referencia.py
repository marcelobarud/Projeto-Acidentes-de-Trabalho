"""Audita CNAE da dimensão CAT contra a classe CNAE 2.0 oficial do IBGE.

Somente leitura sobre snapshot e resposta JSON da API oficial. Não altera dados,
pipeline, modelo semântico ou PBIP. A saída opcional é uma tabela candidata de
correspondência (uma linha por chave da DimCNAE), não uma dimensão de produção.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Iterable


URL_REFERENCIA = "https://servicodados.ibge.gov.br/api/v2/cnae/classes"
EDICAO = "CNAE 2.0 — nível de classe"
CODIGO_LOCAL = re.compile(r"[0-9]{4}\Z")
CODIGO_OFICIAL = re.compile(r"[0-9]{5}\Z")


class ErroCNAE(ValueError):
    """Erro de formato, integridade ou incompatibilidade da referência CNAE."""


def sha256(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def ler_csv(caminho: Path) -> list[dict[str, str]]:
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        if leitor.fieldnames is None:
            raise ErroCNAE(f"CSV sem cabeçalho: {caminho.name}")
        return list(leitor)


def ler_classes(caminho: Path) -> dict[str, dict[str, str]]:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as erro:
        raise ErroCNAE("A resposta JSON da referência não pode ser lida.") from erro
    if not isinstance(dados, list) or not dados:
        raise ErroCNAE("A resposta da API precisa ser uma lista não vazia de classes.")

    classes: dict[str, dict[str, str]] = {}
    prefixos: collections.Counter[str] = collections.Counter()
    for item in dados:
        if not isinstance(item, dict):
            raise ErroCNAE("A referência contém item que não é objeto.")
        codigo = str(item.get("id", ""))
        descricao = str(item.get("descricao", "")).strip()
        if not CODIGO_OFICIAL.fullmatch(codigo) or not descricao:
            raise ErroCNAE("Código ou descrição fora do formato esperado na referência IBGE.")
        if codigo in classes:
            raise ErroCNAE("A referência contém identificador oficial duplicado.")
        try:
            classes[codigo] = ler_classes_item(codigo, descricao, item)
        except (KeyError, TypeError) as erro:
            raise ErroCNAE("A referência oficial não contém hierarquia completa seção/divisão/grupo.") from erro
        prefixos[codigo[:4]] += 1

    if any(total != 1 for total in prefixos.values()):
        raise ErroCNAE("Prefixo de quatro dígitos não identifica classe oficial unicamente.")
    return classes


def mapear_dimensao(dim: Iterable[dict[str, str]], classes: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    prefixos = {codigo[:4]: (codigo, metadados) for codigo, metadados in classes.items()}
    saida: list[dict[str, str]] = []
    chaves: set[str] = set()
    for linha in dim:
        chave = linha.get("Chave", "").strip()
        codigo = linha.get("cnae_codigo", "").strip()
        situacao = linha.get("SituacaoCodigo", "").strip()
        if not chave or chave in chaves:
            raise ErroCNAE("Chave ausente ou duplicada em DimCNAE.")
        chaves.add(chave)

        resultado = "ausente"
        codigo_oficial = ""
        metadados_oficiais = {"descricao_classe_ibge": "", **{
            campo: "" for campo in (
                "codigo_grupo_ibge", "descricao_grupo_ibge", "codigo_divisao_ibge",
                "descricao_divisao_ibge", "codigo_secao_ibge", "descricao_secao_ibge",
            )
        }}
        if situacao.casefold() == "ausente" and codigo not in {"", "0000"}:
            raise ErroCNAE("SituacaoCodigo indica ausência, mas DimCNAE contém código CNAE preenchido.")
        if codigo not in {"", "0000"} and situacao.casefold() != "ausente":
            if CODIGO_LOCAL.fullmatch(codigo) and codigo != "0000" and codigo in prefixos:
                codigo_oficial, metadados = prefixos[codigo]
                metadados_oficiais["descricao_classe_ibge"] = metadados["descricao"]
                metadados_oficiais.update({
                    campo: metadados[campo] for campo in metadados_oficiais
                    if campo != "descricao_classe_ibge"
                })
                resultado = "correspondencia_univoca_por_chave_de_classe"
            else:
                resultado = "sem_correspondencia"
        saida.append({
            "chave_local": chave,
            "codigo_cnae_local": codigo,
            "codigo_classe_ibge": codigo_oficial,
            **metadados_oficiais,
            "resultado": resultado,
            "edicao_referencia": EDICAO,
            "url_referencia": URL_REFERENCIA,
        })
    return saida


def auditar_fato(snapshot: Path, mapa: list[dict[str, str]]) -> dict:
    por_chave = {linha["chave_local"]: linha["resultado"] for linha in mapa}
    totais: collections.Counter[str] = collections.Counter()
    total = 0
    fatos = snapshot / "FatoCAT.csv"
    with fatos.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        if not leitor.fieldnames or "cnae_key" not in leitor.fieldnames:
            raise ErroCNAE("FatoCAT.csv não contém a coluna cnae_key esperada.")
        for linha in leitor:
            chave = linha.get("cnae_key", "").strip()
            if chave not in por_chave:
                raise ErroCNAE("FatoCAT contém chave CNAE ausente da DimCNAE.")
            totais[por_chave[chave]] += 1
            total += 1
    if sum(totais.values()) != total:
        raise ErroCNAE("A reconciliação de linhas da fato CNAE falhou.")
    protegido = any(0 < valor < 20 for valor in totais.values())
    return {
        "registros_fato": total,
        "por_resultado": "suprimido" if protegido else dict(sorted(totais.items())),
        "cobertura_correspondencia_pct": None if protegido or not total else round(100 * totais["correspondencia_univoca_por_chave_de_classe"] / total, 4),
        "reconciliacao": "aprovada" if sum(totais.values()) == total else "reprovada",
    }


def executar_auto_teste() -> None:
    referencia = {
        "86101": {"descricao": "ATIVIDADES DE ATENDIMENTO HOSPITALAR", "codigo_secao_ibge": "Q", "descricao_secao_ibge": "SAUDE HUMANA E SERVICOS SOCIAIS", "codigo_divisao_ibge": "86", "descricao_divisao_ibge": "ATIVIDADES DE ATENCAO A SAUDE HUMANA", "codigo_grupo_ibge": "861", "descricao_grupo_ibge": "ATIVIDADES DE ATENDIMENTO HOSPITALAR"},
        "01113": {"descricao": "CULTIVO DE CEREAIS", "codigo_secao_ibge": "A", "descricao_secao_ibge": "AGRICULTURA", "codigo_divisao_ibge": "01", "descricao_divisao_ibge": "AGRICULTURA", "codigo_grupo_ibge": "011", "descricao_grupo_ibge": "PRODUCAO DE LAVOURAS"},
    }
    dimensao = [
        {"Chave": "8610", "cnae_codigo": "8610", "SituacaoCodigo": "Informado"},
        {"Chave": "4711", "cnae_codigo": "4711", "SituacaoCodigo": "Informado"},
        {"Chave": "ausente", "cnae_codigo": "", "SituacaoCodigo": "Ausente"},
        {"Chave": "0000", "cnae_codigo": "0000", "SituacaoCodigo": "Informado"},
    ]
    resultado = mapear_dimensao(dimensao, referencia)
    assert resultado[0]["codigo_classe_ibge"] == "86101"
    assert resultado[0]["descricao_classe_ibge"] == "ATIVIDADES DE ATENDIMENTO HOSPITALAR"
    assert resultado[0]["codigo_secao_ibge"] == "Q"
    assert resultado[0]["codigo_divisao_ibge"] == "86"
    assert resultado[0]["codigo_grupo_ibge"] == "861"
    assert resultado[1]["resultado"] == "sem_correspondencia"
    assert resultado[2]["resultado"] == "ausente"
    assert resultado[3]["resultado"] == "ausente"
    try:
        mapear_dimensao([dimensao[0], dimensao[0]], referencia)
    except ErroCNAE:
        pass
    else:
        raise AssertionError("Chave DimCNAE duplicada deveria reprovar.")
    try:
        hierarquia = lambda codigo, secao: {
            "grupo": {"id": codigo[:3], "descricao": "grupo", "divisao": {
                "id": codigo[:2], "descricao": "divisao", "secao": {"id": secao, "descricao": "secao"}
            }}
        }
        ler_classes_from_data([
            {"id": "86101", "descricao": "A", **hierarquia("86101", "Q")},
            {"id": "86102", "descricao": "B", **hierarquia("86102", "Q")},
        ])
    except ErroCNAE:
        pass
    else:
        raise AssertionError("Prefixo oficial ambíguo deveria reprovar.")


def ler_classes_from_data(dados: list[dict]) -> dict[str, dict[str, str]]:
    """Validador de payload em memória compartilhado pelo auto-teste."""
    prefixos: collections.Counter[str] = collections.Counter()
    classes: dict[str, dict[str, str]] = {}
    for item in dados:
        codigo, descricao = str(item.get("id", "")), str(item.get("descricao", "")).strip()
        if not CODIGO_OFICIAL.fullmatch(codigo) or not descricao or codigo in classes:
            raise ErroCNAE("Código/descrição duplicado ou inválido.")
        classe = ler_classes_item(codigo, descricao, item)
        classes[codigo] = classe
        prefixos[codigo[:4]] += 1
    if any(total != 1 for total in prefixos.values()):
        raise ErroCNAE("Prefixo de quatro dígitos não identifica classe oficial unicamente.")
    return classes


def ler_classes_item(codigo: str, descricao: str, item: dict) -> dict[str, str]:
    """Extrai e valida hierarquia oficial do objeto de classe da API."""
    try:
        grupo = item["grupo"]
        divisao = grupo["divisao"]
        secao = divisao["secao"]
    except (KeyError, TypeError) as erro:
        raise ErroCNAE("A referência oficial não contém hierarquia completa seção/divisão/grupo.") from erro
    hierarquia = {
        "codigo_grupo_ibge": str(grupo["id"]), "descricao_grupo_ibge": str(grupo["descricao"]).strip(),
        "codigo_divisao_ibge": str(divisao["id"]), "descricao_divisao_ibge": str(divisao["descricao"]).strip(),
        "codigo_secao_ibge": str(secao["id"]), "descricao_secao_ibge": str(secao["descricao"]).strip(),
    }
    if (not re.fullmatch(r"[0-9]{3}", hierarquia["codigo_grupo_ibge"])
            or not re.fullmatch(r"[0-9]{2}", hierarquia["codigo_divisao_ibge"])
            or not hierarquia["codigo_secao_ibge"]
            or not all(hierarquia[campo] for campo in (
                "descricao_grupo_ibge", "descricao_divisao_ibge", "descricao_secao_ibge"
            ))
            or not codigo.startswith(hierarquia["codigo_divisao_ibge"])
            or not codigo.startswith(hierarquia["codigo_grupo_ibge"])):
        raise ErroCNAE("A hierarquia seção/divisão/grupo está inconsistente com a classe oficial.")
    return {"descricao": descricao, **hierarquia}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="pasta do snapshot dimensional local")
    parser.add_argument("--referencia-json", type=Path, help="resposta salva da API CNAE classes do IBGE")
    parser.add_argument("--saida-csv", type=Path, help="caminho opcional para tabela candidata de correspondência")
    parser.add_argument("--auto-teste", action="store_true", help="executa casos sintéticos sem acessar arquivos locais")
    args = parser.parse_args()
    if args.auto_teste:
        executar_auto_teste()
        print("Auto-testes CNAE: aprovados (correspondência, ausência, não correspondência, chave duplicada e colisão de prefixo).")
        return 0
    if not args.snapshot or not args.referencia_json:
        parser.error("--snapshot e --referencia-json são obrigatórios fora de --auto-teste")

    classes = ler_classes(args.referencia_json)
    dimensao = ler_csv(args.snapshot / "DimCNAE.csv")
    required = {"Chave", "cnae_codigo", "SituacaoCodigo"}
    if dimensao and not required.issubset(dimensao[0]):
        raise ErroCNAE("DimCNAE.csv não contém o esquema esperado para a auditoria CNAE.")
    mapa = mapear_dimensao(dimensao, classes)
    resultado = {
        "referencia": {
            "url": URL_REFERENCIA,
            "edicao": EDICAO,
            "sha256_payload": sha256(args.referencia_json),
            "classes": len(classes),
            "prefixos_4_digitos_com_colisao": 0,
        },
        "snapshot": {
            "sha256_dimcnae": sha256(args.snapshot / "DimCNAE.csv"),
            "chaves_dimensao": len(mapa),
            "por_resultado_dimensao": dict(sorted(collections.Counter(item["resultado"] for item in mapa).items())),
            "fato": auditar_fato(args.snapshot, mapa),
        },
        "regra": "código local com 4 dígitos é comparado exatamente ao prefixo de 4 dígitos do id oficial de classe com 5 dígitos; não remove dígito do código local nem infere subclasse",
        "escopo": "auditoria/crosswalk candidato; sem alteração do snapshot, pipeline ou modelo",
    }
    if args.saida_csv:
        destino = args.saida_csv.resolve()
        snapshot = args.snapshot.resolve()
        dados_protegidos = (Path(__file__).resolve().parents[2] / "data").resolve()
        if destino.is_relative_to(snapshot) or destino.is_relative_to(dados_protegidos):
            raise ErroCNAE("Destino deve ficar fora do snapshot e dos dados ativos.")
        args.saida_csv.parent.mkdir(parents=True, exist_ok=True)
        campos = list(mapa[0]) if mapa else ["chave_local", "codigo_cnae_local", "codigo_classe_ibge", "descricao_classe_ibge", "resultado", "edicao_referencia", "url_referencia"]
        with args.saida_csv.open("x", encoding="utf-8-sig", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";", lineterminator="\n")
            escritor.writeheader()
            escritor.writerows(mapa)
        resultado["crosswalk_candidato"] = {"sha256": sha256(args.saida_csv), "linhas": len(mapa), "escrito": True}
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ErroCNAE, OSError, UnicodeError, csv.Error) as erro:
        print(f"Erro CNAE: {erro}", file=sys.stderr)
        sys.exit(2)
