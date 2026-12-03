"""Gera snapshot dimensional candidato isolado para a Fase 4.2.5.

O script nunca altera nem ativa o snapshot configurado. A saída deve ficar
fora do repositório; somente DimCBO e DimCNAE recebem atributos candidatos.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.cat.publicacao_dimensional import validar_snapshot
from scripts.configurar_powerbi import configurar


CODIFICACAO = "utf-8-sig"
DELIMITADOR = ";"
DIMENSOES = ("DimCBO", "DimCNAE")
FATO = "FatoCAT.csv"
COLUNAS_CBO_BASE = ("Chave", "Rotulo", "cbo_codigo", "SituacaoCodigo")
COLUNAS_CNAE_BASE = ("Chave", "Rotulo", "cnae_codigo", "SituacaoCodigo")
COLUNAS_CNAE_CANDIDATO = (
    "chave_local", "codigo_cnae_local", "codigo_classe_ibge", "descricao_classe_ibge",
    "codigo_grupo_ibge", "descricao_grupo_ibge", "codigo_divisao_ibge",
    "descricao_divisao_ibge", "codigo_secao_ibge", "descricao_secao_ibge",
    "resultado", "edicao_referencia", "url_referencia",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for bloco in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def ler_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding=CODIFICACAO, newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=DELIMITADOR, strict=True)
        if not leitor.fieldnames or len(set(leitor.fieldnames)) != len(leitor.fieldnames):
            raise ValueError(f"Cabeçalho inválido ou duplicado em {path.name}.")
        linhas = list(leitor)
        if any(None in linha or any(v is None for v in linha.values()) for linha in linhas):
            raise ValueError(f"Largura inconsistente em {path.name}.")
        return list(leitor.fieldnames), linhas


def gravar_csv(path: Path, colunas: list[str], linhas: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        escritor = csv.DictWriter(
            stream, fieldnames=colunas, delimiter=DELIMITADOR,
            lineterminator="\r\n", extrasaction="raise",
        )
        escritor.writeheader()
        escritor.writerows(linhas)


def metadados_arquivo(path: Path, linhas: int | None = None, colunas: list[str] | None = None) -> dict:
    dados = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    if linhas is not None:
        dados["linhas"] = linhas
    if colunas is not None:
        dados["colunas"] = colunas
    return dados


def validar_csv_dimensao(path: Path, key: str) -> tuple[list[str], dict[str, dict[str, str]]]:
    colunas, linhas = ler_csv(path)
    mapa: dict[str, dict[str, str]] = {}
    for linha in linhas:
        chave = linha.get(key, "")
        if not chave or chave in mapa:
            raise ValueError(f"Chave vazia ou duplicada na dimensão {path.name}.")
        mapa[chave] = linha
    return colunas, mapa


def copiar_snapshot(origem: Path, saida: Path) -> None:
    if saida.exists():
        raise FileExistsError(f"A saída já existe; escolha outro diretório: {saida}")
    saida.mkdir(parents=True)
    for item in origem.iterdir():
        if item.is_file() and item.name.endswith(".csv"):
            shutil.copyfile(item, saida / item.name)


def enriquecer_cbo(origem: Path, candidato: Path, saida: Path) -> tuple[list[str], list[dict[str, str]]]:
    base_colunas, base = ler_csv(origem)
    cand_colunas, cand = ler_csv(candidato)
    if tuple(base_colunas) != COLUNAS_CBO_BASE or tuple(cand_colunas[:4]) != COLUNAS_CBO_BASE:
        raise ValueError("Esquema-base CBO inesperado; nenhuma transformação aplicada.")
    base_por_chave = {linha["Chave"]: linha for linha in base}
    cand_por_chave = {linha["Chave"]: linha for linha in cand}
    if len(base_por_chave) != len(base) or len(cand_por_chave) != len(cand):
        raise ValueError("Chaves CBO duplicadas.")
    if set(base_por_chave) != set(cand_por_chave):
        raise ValueError("A cobertura de chaves CBO candidata diverge da dimensão local.")
    extras = cand_colunas[4:]
    if not extras or set(extras) & set(base_colunas):
        raise ValueError("Colunas candidatas CBO ausentes ou em conflito.")
    linhas = []
    for key in sorted(base_por_chave):
        original, referencia = base_por_chave[key], cand_por_chave[key]
        if any(original[campo] != referencia[campo] for campo in COLUNAS_CBO_BASE):
            raise ValueError("O candidato CBO altera um atributo original; transformação recusada.")
        linhas.append({**original, **{campo: referencia[campo] for campo in extras}})
    colunas = [*base_colunas, *extras]
    gravar_csv(saida, colunas, linhas)
    return colunas, linhas


def enriquecer_cnae(origem: Path, candidato: Path, saida: Path) -> tuple[list[str], list[dict[str, str]]]:
    base_colunas, base = ler_csv(origem)
    cand_colunas, cand = ler_csv(candidato)
    if tuple(base_colunas) != COLUNAS_CNAE_BASE or tuple(cand_colunas) != COLUNAS_CNAE_CANDIDATO:
        raise ValueError("Esquema CNAE inesperado; nenhuma transformação aplicada.")
    base_por_chave = {linha["Chave"]: linha for linha in base}
    cand_por_chave = {linha["chave_local"]: linha for linha in cand}
    if len(base_por_chave) != len(base) or len(cand_por_chave) != len(cand):
        raise ValueError("Chaves CNAE duplicadas.")
    if set(base_por_chave) != set(cand_por_chave):
        raise ValueError("A cobertura de chaves CNAE candidata diverge da dimensão local.")
    extras = [campo for campo in cand_colunas if campo not in {"chave_local", "codigo_cnae_local"}]
    if set(extras) & set(base_colunas):
        raise ValueError("Colunas candidatas CNAE em conflito com a dimensão local.")
    linhas = []
    for key in sorted(base_por_chave):
        original, referencia = base_por_chave[key], cand_por_chave[key]
        if original["cnae_codigo"] != referencia["codigo_cnae_local"]:
            raise ValueError("Código CNAE local divergente para a mesma chave.")
        linhas.append({**original, **{campo: referencia[campo] for campo in extras}})
    colunas = [*base_colunas, *extras]
    gravar_csv(saida, colunas, linhas)
    return colunas, linhas


def validar_integridade(saida: Path, manifesto_origem: dict, metadados_dim: dict) -> dict:
    mapas: dict[str, set[str]] = {}
    chaves_dimensoes = {"DimRecurso": 3, "DimAnatomia": 4, "DimTipoAcidente": 5,
                        "DimCNAE": 6, "DimCBO": 7, "DimSexo": 8,
                        "DimFaixaEtaria": 9, "DimNaturezaLesao": 10,
                        "DimAgenteCausador": 11}
    for nome, coluna in chaves_dimensoes.items():
        key = "arquivo_origem" if nome == "DimRecurso" else "Chave"
        cols, mapa = validar_csv_dimensao(saida / f"{nome}.csv", key)
        mapas[nome] = set(mapa)
        if len(mapa) != metadados_dim[nome]["linhas"]:
            raise ValueError(f"Contagem alterada em {nome}.")

    referencias = {
        "DimRecurso": "arquivo_origem", "DimAnatomia": "chave_anatomica",
        "DimTipoAcidente": "tipo_acidente_key", "DimCNAE": "cnae_key",
        "DimCBO": "cbo_key", "DimSexo": "sexo_key", "DimFaixaEtaria": "faixa_etaria_key",
        "DimNaturezaLesao": "natureza_lesao_key", "DimAgenteCausador": "agente_causador_key",
    }
    colunas_fato = manifesto_origem["tabelas"]["FatoCAT"]["colunas"]
    fk_indices = {colunas_fato.index(campo): dimensao for dimensao, campo in referencias.items()}
    registros = 0
    with (saida / FATO).open("r", encoding=CODIFICACAO, newline="") as stream:
        leitor = csv.reader(stream, delimiter=DELIMITADOR, strict=True)
        if next(leitor, None) != colunas_fato:
            raise ValueError("O esquema de FatoCAT foi alterado.")
        for linha in leitor:
            if len(linha) != len(colunas_fato):
                raise ValueError("Largura inválida em FatoCAT.")
            for indice, dimensao in fk_indices.items():
                if linha[indice] not in mapas[dimensao]:
                    raise ValueError(f"Chave órfã detectada em {dimensao}.")
            registros += 1
    if registros != manifesto_origem["registros"]:
        raise ValueError("FatoCAT diverge da contagem original.")
    return {"linhas_fato": registros, "chaves_orfas": 0,
            "chaves_duplicadas": 0, "dimensoes_com_chaves_unicas": len(mapas)}


def reconciliar_jan_set(pasta: Path) -> dict:
    """Recalcula o recorte de ocorrência Jan–Set/2026 sem usar medidas do modelo."""
    _, anatomia = validar_csv_dimensao(pasta / "DimAnatomia.csv", "Chave")
    elegiveis = {chave: linha["regiao_visualizavel"] == "sim" for chave, linha in anatomia.items()}
    total = elegiveis_n = 0
    with (pasta / FATO).open("r", encoding=CODIFICACAO, newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=DELIMITADOR, strict=True)
        for linha in leitor:
            data = linha["data_acidente"]
            if "2026-01-01" <= data <= "2026-09-30":
                total += 1
                elegiveis_n += elegiveis[linha["chave_anatomica"]]
    resultado = {"data_acidente_de": "2026-01-01", "data_acidente_ate": "2026-09-30",
                 "registros_cat": total, "elegiveis_silhueta": elegiveis_n,
                 "fora_da_silhueta": total - elegiveis_n}
    esperado = {"registros_cat": 624843, "elegiveis_silhueta": 525062,
                "fora_da_silhueta": 99781}
    if {chave: resultado[chave] for chave in esperado} != esperado:
        raise ValueError("Reconciliação independente Jan–Set/2026 diverge dos totais de referência.")
    return resultado


def executar(snapshot: Path, cbo: Path, cnae: Path, saida: Path) -> dict:
    inicio = time.perf_counter()
    snapshot, cbo, cnae = (p.resolve(strict=True) for p in (snapshot, cbo, cnae))
    saida = saida.resolve()
    if saida == ROOT or ROOT in saida.parents:
        raise ValueError("A saída deve ficar fora do repositório para manter o candidato local e isolado.")
    manifesto_path = snapshot / "manifesto.json"
    manifesto_base = json.loads(manifesto_path.read_text(encoding="utf-8"))
    validar_snapshot(snapshot, manifesto_base)

    saida.parent.mkdir(parents=True, exist_ok=True)
    copiar_snapshot(snapshot, saida)
    shutil.copyfile(manifesto_path, saida / "manifesto.json")
    (saida / "manifesto.json").rename(saida / "manifesto-origem.json")
    cbo_cols, cbo_rows = enriquecer_cbo(snapshot / "DimCBO.csv", cbo, saida / "DimCBO.csv")
    cnae_cols, cnae_rows = enriquecer_cnae(snapshot / "DimCNAE.csv", cnae, saida / "DimCNAE.csv")

    # Valores de referência conhecidos, sem alterar regras ou completar códigos.
    cbo_010105 = next(row for row in cbo_rows if row["Chave"] == "010105")
    if cbo_010105.get("TituloOficialCBO") != "Oficial general da aeronáutica":
        raise ValueError("Valor conhecido CBO 010105 não confere com o candidato informado.")
    cnae_0111 = next(row for row in cnae_rows if row["Chave"] == "0111")
    if (cnae_0111.get("codigo_classe_ibge"), cnae_0111.get("descricao_classe_ibge")) != (
        "01113", "CULTIVO DE CEREAIS"
    ):
        raise ValueError("Valor conhecido CNAE 0111 não confere com a referência consultada.")
    if any(row["Chave"] == "000000" and row.get("TituloOficialCBO") for row in cbo_rows):
        raise ValueError("O marcador CBO 000000 não deve receber título oficial.")

    dimensoes = {}
    for nome in manifesto_base["tabelas"]:
        path = saida / f"{nome}.csv"
        if nome == "DimCBO":
            linhas, colunas = len(cbo_rows), cbo_cols
        elif nome == "DimCNAE":
            linhas, colunas = len(cnae_rows), cnae_cols
        else:
            meta = manifesto_base["tabelas"][nome]
            linhas, colunas = meta["linhas"], meta["colunas"]
        dimensoes[nome] = metadados_arquivo(path, linhas, colunas)

    integridade = validar_integridade(saida, manifesto_base, dimensoes)
    recorte_jan_set = reconciliar_jan_set(saida)
    for nome, meta in manifesto_base["tabelas"].items():
        if nome not in DIMENSOES:
            original = snapshot / f"{nome}.csv"
            copia = saida / f"{nome}.csv"
            if sha256(original) != sha256(copia) or original.stat().st_size != copia.stat().st_size:
                raise ValueError(f"O arquivo não-alvo {nome}.csv não foi preservado byte a byte.")

    entradas = {
        "snapshot_configurado": manifesto_base["snapshot"],
        "sha256_manifesto_origem": sha256(manifesto_path),
        "sha256_snapshot": {nome: sha256(snapshot / f"{nome}.csv") for nome in manifesto_base["tabelas"]},
        "candidato_cbo": {"sha256": sha256(cbo), "bytes": cbo.stat().st_size},
        "crosswalk_cnae": {"sha256": sha256(cnae), "bytes": cnae.stat().st_size},
    }
    identidade = hashlib.sha256(json.dumps(entradas, sort_keys=True, ensure_ascii=False,
                                               separators=(",", ":")).encode("utf-8")).hexdigest()
    manifesto = {
        "tipo": "snapshot_dimensional_candidato_fase_4_2_5",
        "status": "candidato_nao_homologado",
        "promovido": False,
        "ponteiro_alterado": False,
        "identidade_candidata": identidade,
        "origem": entradas,
        "contrato_producao": "não aplicado: colunas candidatas ainda não homologadas",
        "transformacao": {
            "DimCBO": "left join exato pela Chave; atributos originais preservados; códigos sem correspondência mantidos sem inferência",
            "DimCNAE": "left join exato pela Chave e conferência do codigo_cnae_local; atributos originais preservados",
            "FatoCAT": "inalterada byte a byte; nenhum recálculo, deduplicação ou reclassificação",
            "outros_arquivos": "copiados byte a byte",
        },
        "valores_conhecidos": {
            "CBO_010105_TituloOficialCBO": cbo_010105["TituloOficialCBO"],
            "CNAE_0111_codigo_classe_ibge": cnae_0111["codigo_classe_ibge"],
            "CNAE_0111_descricao_classe_ibge": cnae_0111["descricao_classe_ibge"],
        },
        "integridade": integridade,
        "reconciliacao_independente_jan_set_2026": recorte_jan_set,
        "tabelas": dimensoes,
        "arquivos_copiados": {"manifesto-origem.json": metadados_arquivo(saida / "manifesto-origem.json")},
        "tempo_execucao_segundos": round(time.perf_counter() - inicio, 3),
        "tamanho_arquivos_dados_bytes": sum(
            p.stat().st_size for p in saida.iterdir()
            if p.is_file() and p.name != "manifesto-candidato.json"
        ),
    }
    with (saida / "manifesto-candidato.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n")
    return manifesto


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cbo", type=Path, default=Path(tempfile.gettempdir()) / "fase-4-2-5-cbo" / "DimCBO.candidato.csv")
    parser.add_argument("--cnae", type=Path, default=Path(tempfile.gettempdir()) / "cnae-crosswalk-candidato-20261202.csv")
    parser.add_argument("--saida", type=Path, default=Path(tempfile.gettempdir()) / "cat-fase-4-2-5-candidato")
    args = parser.parse_args()
    try:
        # Valida a configuração vigente sem escrevê-la, sem publicar e sem trocar ponteiros.
        configuracao = configurar(ROOT, verificar=True)
        snapshot = ROOT / "data" / "analitica" / "cat-dimensional" / configuracao["snapshot"]
        manifesto = executar(snapshot, args.cbo, args.cnae, args.saida)
    except (OSError, ValueError, KeyError, StopIteration) as erro:
        print(f"Candidato não criado: {erro}", file=sys.stderr)
        return 1
    print(json.dumps({"saida": str(args.saida.resolve()), **manifesto}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
