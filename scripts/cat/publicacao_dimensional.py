"""Materializa a estrela da CAT sem alterar a composição da publicação plana."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

from .pipeline import Area, bloqueio, digest, gravar_json, ler_json
from .publicacao_analitica import CAMPOS_ANALITICOS, POLITICA, _verificar_caminho_local, validar_publicacao


CONTRATO = "cat-dimensional-v2"
CONTRATO_V3 = "cat-dimensional-v3"
VERSAO_REGRAS_V3 = "cat-dimensional-v3-enriquecimento-r1"
VERSAO_REGRAS_V3_GEO = "cat-dimensional-v3-integracao-geografia-r1"
AUSENTE = "§AUSENTE§"
FATO = "FatoCAT"
ANATOMIA = "DimAnatomia"
RECURSO = "DimRecurso"
SIMPLES = {
    "DimTipoAcidente": ("tipo_acidente_key", "tipo_acidente_original"),
    "DimCNAE": ("cnae_key", "cnae_codigo"),
    "DimCBO": ("cbo_key", "cbo_codigo"),
    "DimSexo": ("sexo_key", "sexo_original"),
    "DimFaixaEtaria": ("faixa_etaria_key", "faixa_etaria_na_ocorrencia"),
    "DimNaturezaLesao": ("natureza_lesao_key", "natureza_lesao_original"),
    "DimAgenteCausador": ("agente_causador_key", "agente_causador_original"),
}
CAMPOS_ANATOMIA = (
    "parte_corpo_original", "grupo_anatomico", "subregiao_anatomica",
    "status_mapeamento_anatomico", "regiao_visualizavel",
)
SCHEMAS = {
    FATO: ("data_acidente", "data_emissao_cat", "indicador_obito_acidente", "arquivo_origem",
           "chave_anatomica", *(chave for chave, _ in SIMPLES.values())),
    ANATOMIA: ("Chave", *CAMPOS_ANATOMIA, "CategoriaExclusao", "OrdemAnatomica"),
    RECURSO: ("arquivo_origem", "recurso_id", "competencia_nominal", "sha256_arquivo", "registros_manifesto"),
    **{nome: ("Chave", "Rotulo", atributo, *(("SituacaoCodigo",) if nome in {"DimCNAE", "DimCBO"} else ()))
       for nome, (_, atributo) in SIMPLES.items()},
}
SCHEMAS_V3 = {
    **SCHEMAS,
    "DimCBO": (*SCHEMAS["DimCBO"], "StatusCorrespondenciaCBO", "TituloOficialCBO",
               "CodigoGrandeGrupoCBO", "TituloGrandeGrupoCBO", "CodigoSubgrupoPrincipalCBO",
               "TituloSubgrupoPrincipalCBO", "CodigoSubgrupoCBO", "TituloSubgrupoCBO",
               "CodigoFamiliaCBO", "TituloFamiliaCBO"),
    "DimCNAE": (*SCHEMAS["DimCNAE"], "codigo_classe_ibge", "descricao_classe_ibge",
                "codigo_grupo_ibge", "descricao_grupo_ibge", "codigo_divisao_ibge",
                "descricao_divisao_ibge", "codigo_secao_ibge", "descricao_secao_ibge",
                "resultado", "edicao_referencia", "url_referencia"),
}
COLUNAS_DIM_UF = (
    "Chave", "CodigoIBGE_UF", "SiglaUF", "NomeUFOficial", "RegiaoBrasileira", "StatusCorrespondenciaUF",
)
COLUNAS_AUDITORIA_UF = (
    "arquivo_origem", "recurso_id", "posicao_linha_origem", "uf_empregador_original", "StatusCorrespondenciaUF",
)
SCHEMAS_V3_GEO = {
    **SCHEMAS_V3,
    FATO: (*SCHEMAS_V3[FATO], "uf_empregador_key"),
    "DimUFEmpregador": COLUNAS_DIM_UF,
    "AuditoriaGeografiaUF": COLUNAS_AUDITORIA_UF,
}
SCHEMA_FATO_CANDIDATO_GEO = (*SCHEMAS_V3[FATO], "posicao_linha_origem", "uf_empregador_key")
ORDEM = ("Cabeca", "Pescoco", "Ombros", "Bracos", "Maos", "Sistemas", "Tronco", "TroncoGeral", "Dorso",
         "Quadris", "Superiores", "Inferiores", "Pernas", "Joelhos", "Pes", "Multiplas", "SemLocal")
EXCLUSOES = {
    "partes_multiplas": "Partes múltiplas", "sistema_aparelho": "Sistemas e aparelhos",
    "lesao_sem_localizacao": "Lesão sem localização", "regiao_ampla": "Região ampla", "ausente": "Ausente",
    "sem_correspondencia": "Sem correspondência", "categoria_generica": "Categoria genérica", "ambiguo": "Ambíguo",
}
REFERENCIAS = {RECURSO: 3, ANATOMIA: 4, **{nome: i for i, nome in enumerate(SIMPLES, 5)}}
REFERENCIAS_V3_GEO = {**REFERENCIAS, "DimUFEmpregador": len(SCHEMAS_V3[FATO])}


def _arquivo(pasta, nome):
    return pasta / f"{nome}.csv"


def _identidade(origem_sha):
    return hashlib.sha256(f"{CONTRATO}\n{origem_sha}".encode()).hexdigest()


def _chave_textual(valor):
    if valor == AUSENTE:
        raise ValueError("Valor publicado coincide com a chave reservada de ausência.")
    return valor if valor.strip() else AUSENTE


def _registro_dimensao(nome, valor):
    chave = _chave_textual(valor)
    linha = (chave, "Sem informação" if chave == AUSENTE else valor, "" if chave == AUSENTE else valor)
    if nome in {"DimCNAE", "DimCBO"}:
        estado = "Ausente" if chave == AUSENTE else "Informado"
        if nome == "DimCBO":
            estado = f"Código {estado.lower()}"
            if chave == "000000":
                linha = (chave, "000000 · marcador de ausência", valor)
                estado = "Marcador 000000"
        linha += (estado,)
    return linha


def _registro_anatomia(registro):
    atributos = tuple(registro[campo] for campo in CAMPOS_ANATOMIA)
    return _classificar_anatomia(atributos)


@lru_cache(maxsize=256)
def _classificar_anatomia(atributos):
    _, grupo, _, status, visualizavel = atributos
    if visualizavel not in {"sim", "nao"}:
        raise ValueError("Elegibilidade anatômica inválida.")
    natural = json.dumps(atributos, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    chave = int.from_bytes(hashlib.sha256(natural).digest()[:4], "big")
    categoria = "Representável na silhueta" if visualizavel == "sim" else EXCLUSOES.get(status, "Status desconhecido")
    ordem = ORDEM.index(grupo) + 1 if grupo in ORDEM else 999
    return chave, *atributos, categoria, ordem


def _ler_csv(stream, colunas):
    linhas = csv.reader(stream, delimiter=";", strict=True)
    if next(linhas, None) != list(colunas):
        raise ValueError("Esquema CSV divergente.")
    for linha in linhas:
        if len(linha) != len(colunas):
            raise ValueError("Largura CSV divergente.")
        yield linha


def _materializar(pasta, origem, manifesto):
    dimensoes = {nome: {} for nome in REFERENCIAS}
    recursos = {r["competencia_nominal"]: r for r in manifesto["recursos"]}
    limites = {campo: [None, None] for campo in SCHEMAS[FATO][:2]}
    contagens = Counter()
    total = 0
    with _arquivo(pasta, FATO).open("w", encoding="utf-8", newline="") as stream:
        fato = csv.writer(stream, delimiter=";", lineterminator="\r\n")
        fato.writerow(SCHEMAS[FATO])
        for item in manifesto["arquivos"]:
            nome = item["nome"]
            competencia = nome.removeprefix("CAT-").removesuffix(".csv")
            recurso = recursos[competencia]
            dimensoes[RECURSO][nome] = (nome, recurso["recurso_id"], competencia, item["sha256"], item["registros"])
            with (origem / nome).open(encoding="utf-8", newline="") as entrada:
                for linha in _ler_csv(entrada, CAMPOS_ANALITICOS):
                    registro = dict(zip(CAMPOS_ANALITICOS, linha))
                    if (registro["competencia_nominal"], registro["recurso_id"]) != (competencia, recurso["recurso_id"]):
                        raise ValueError("Linha com recurso de origem divergente.")
                    for campo, intervalo in limites.items():
                        valor = registro[campo]
                        if valor:
                            if date.fromisoformat(valor).isoformat() != valor:
                                raise ValueError("Data fora do formato ISO.")
                            intervalo[0] = min(intervalo[0] or valor, valor)
                            intervalo[1] = max(intervalo[1] or valor, valor)
                    anatomia = _registro_anatomia(registro)
                    anterior = dimensoes[ANATOMIA].setdefault(anatomia[0], anatomia)
                    if anterior != anatomia:
                        raise ValueError("Colisão de chave substituta em DimAnatomia.")
                    chaves = []
                    for tabela, (_, atributo) in SIMPLES.items():
                        valor = registro[atributo]
                        chave = _chave_textual(valor)
                        if chave not in dimensoes[tabela]:
                            dimensoes[tabela][chave] = _registro_dimensao(tabela, valor)
                        chaves.append(chave)
                    fato.writerow([*(registro[c] for c in SCHEMAS[FATO][:3]), nome, anatomia[0], *chaves])
                    contagens[registro["regiao_visualizavel"]] += 1
                    total += 1
    if (total, contagens["sim"], contagens["nao"]) != (
        manifesto["registros"], manifesto["elegiveis_silhueta"], manifesto["fora_da_silhueta"]
    ):
        raise ValueError("As contagens materializadas divergem da publicação plana.")
    linhas = {FATO: total}
    for nome, registros in dimensoes.items():
        with _arquivo(pasta, nome).open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.writer(stream, delimiter=";", lineterminator="\r\n")
            escritor.writerow(SCHEMAS[nome])
            escritor.writerows(registros[chave] for chave in sorted(registros))
        linhas[nome] = len(registros)
    return linhas, limites


def validar_snapshot(pasta, manifesto):
    """Confere arquivos físicos, unicidade, chaves órfãs e contagens publicadas."""
    tabelas = manifesto["tabelas"]
    if (manifesto["contrato"] != CONTRATO or manifesto["politica"] != POLITICA
            or set(tabelas) != set(SCHEMAS)
            or {p.name for p in pasta.iterdir()} != {"manifesto.json", *(f"{n}.csv" for n in SCHEMAS)}):
        raise ValueError("Snapshot dimensional fora do contrato.")
    chaves = {}
    elegibilidade = {}
    contagens = Counter()
    limites = {campo: [None, None] for campo in SCHEMAS[FATO][:2]}
    for nome in (*REFERENCIAS, FATO):
        caminho = _verificar_caminho_local(_arquivo(pasta, nome), pasta, "file")
        metadados = tabelas[nome]
        if (metadados["colunas"] != list(SCHEMAS[nome]) or metadados["bytes"] != caminho.stat().st_size
                or metadados["sha256"] != digest(caminho)):
            raise ValueError(f"Metadados ou SHA-256 divergentes em {nome}.")
        contagem = 0
        with caminho.open(encoding="utf-8", newline="") as stream:
            linhas = _ler_csv(stream, SCHEMAS[nome])
            if nome == FATO:
                for linha in linhas:
                    for dimensao, coluna in REFERENCIAS.items():
                        if linha[coluna] not in chaves[dimensao]:
                            raise ValueError(f"Chave órfã para {dimensao}.")
                    for campo, valor in zip(limites, linha[:2]):
                        if valor:
                            intervalo = limites[campo]
                            intervalo[0] = min(intervalo[0] or valor, valor)
                            intervalo[1] = max(intervalo[1] or valor, valor)
                    contagens[elegibilidade[linha[REFERENCIAS[ANATOMIA]]]] += 1
                    contagem += 1
            else:
                conjunto = set()
                chaves[nome] = conjunto
                equivalentes = set()
                for linha in linhas:
                    chave = linha[0]
                    equivalente = chave.casefold()
                    if not chave or equivalente in equivalentes:
                        raise ValueError(f"Chave ausente ou duplicada em {nome}.")
                    conjunto.add(chave)
                    equivalentes.add(equivalente)
                    if nome == ANATOMIA:
                        elegibilidade[chave] = linha[5]
                    contagem += 1
        if contagem != metadados["linhas"]:
            raise ValueError(f"Contagem dimensional divergente em {nome}.")
    if tabelas[FATO]["linhas"] != manifesto["registros"]:
        raise ValueError("Quantidade de registros da fato diverge do manifesto.")
    if (contagens["sim"] != manifesto["elegiveis_silhueta"]
            or contagens["nao"] != manifesto["fora_da_silhueta"]
            or set(contagens) - {"sim", "nao"} or limites != manifesto["limites_temporais"]
            or manifesto["integridade"] != {"chaves_orfas": 0, "chaves_duplicadas": 0}):
        raise ValueError("Elegibilidade, limites temporais ou integridade divergentes.")


def _ler_dimensao_candidata(caminho, colunas_base):
    with caminho.open(encoding="utf-8-sig", newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=";", strict=True)
        colunas = leitor.fieldnames or []
        if colunas[:len(colunas_base)] != list(colunas_base) or len(set(colunas)) != len(colunas):
            raise ValueError(f"Esquema de dimensão incompatível: {caminho.name}.")
        linhas = list(leitor)
        if any(None in linha or any(valor is None for valor in linha.values()) for linha in linhas):
            raise ValueError(f"Largura CSV divergente em {caminho.name}.")
        if any(set(linha) != set(colunas) for linha in linhas):
            raise ValueError(f"Campos CSV divergentes em {caminho.name}.")
    return colunas, linhas


def _gravar_dimensao_candidata(caminho, colunas, linhas):
    with caminho.open("w", encoding="utf-8", newline="") as stream:
        escritor = csv.DictWriter(stream, fieldnames=colunas, delimiter=";", lineterminator="\r\n",
                                  extrasaction="raise")
        escritor.writeheader()
        escritor.writerows(linhas)


def validar_snapshot_v3(pasta, manifesto):
    """Valida candidato enriquecido sem alterar a validação estrita do contrato v2."""
    if manifesto.get("versao_regras") == VERSAO_REGRAS_V3_GEO:
        return validar_snapshot_v3_geografia(pasta, manifesto)
    tabelas = manifesto["tabelas"]
    origem = manifesto.get("origem", {})
    referencias = manifesto.get("referencias", {})
    cbo_ref, cnae_ref = referencias.get("CBO", {}), referencias.get("CNAE", {})
    try:
        identidade_esperada = hashlib.sha256(
            (f"{CONTRATO_V3}\n{VERSAO_REGRAS_V3}\n{origem['sha256_manifesto_v2']}\n"
             f"{cbo_ref['sha256'].upper()}\n{cnae_ref['sha256']}").encode()
        ).hexdigest()
    except (KeyError, AttributeError):
        raise ValueError("Proveniência das referências v3 incompleta.")
    if (manifesto.get("contrato") != CONTRATO_V3 or manifesto.get("ativado") is not False
            or manifesto.get("versao_regras") != VERSAO_REGRAS_V3
            or manifesto.get("identidade_publicacao") != identidade_esperada
            or manifesto.get("integridade") != {"chaves_orfas": 0, "chaves_duplicadas": 0,
                                                "tabelas_nao_enriquecidas_identicas": True}
            or set(tabelas) != set(SCHEMAS)
            or manifesto.get("snapshot") != f"snapshot-v3-{manifesto.get('identidade_publicacao', '')[:24]}"
            or any(tabelas[nome].get("colunas") != list(colunas) for nome, colunas in SCHEMAS_V3.items())
            or {p.name for p in pasta.iterdir()} != {"manifesto.json", *(f"{n}.csv" for n in SCHEMAS)}):
        raise ValueError("Snapshot candidato v3 fora do contrato.")

    chaves = {}
    elegibilidade = {}
    contagens = Counter()
    limites = {campo: [None, None] for campo in SCHEMAS[FATO][:2]}
    for nome in (*REFERENCIAS, FATO):
        caminho = _arquivo(pasta, nome)
        metadados = tabelas[nome]
        colunas = SCHEMAS_V3[nome]
        if (metadados["colunas"] != list(colunas) or metadados["bytes"] != caminho.stat().st_size
                or metadados["sha256"] != digest(caminho)):
            raise ValueError(f"Metadados ou SHA-256 divergentes em {nome}.")
        contagem = 0
        with caminho.open(encoding="utf-8-sig", newline="") as stream:
            linhas = _ler_csv(stream, colunas)
            if nome == FATO:
                for linha in linhas:
                    for dimensao, coluna in REFERENCIAS.items():
                        if linha[coluna] not in chaves[dimensao]:
                            raise ValueError(f"Chave órfã para {dimensao}.")
                    for campo, valor in zip(limites, linha[:2]):
                        if valor:
                            intervalo = limites[campo]
                            intervalo[0] = min(intervalo[0] or valor, valor)
                            intervalo[1] = max(intervalo[1] or valor, valor)
                    contagens[elegibilidade[linha[REFERENCIAS[ANATOMIA]]]] += 1
                    contagem += 1
            else:
                conjunto = set()
                chaves[nome] = conjunto
                equivalentes = set()
                for linha in linhas:
                    chave = linha[0]
                    if not chave or chave.casefold() in equivalentes:
                        raise ValueError(f"Chave ausente ou duplicada em {nome}.")
                    conjunto.add(chave)
                    equivalentes.add(chave.casefold())
                    if nome == ANATOMIA:
                        elegibilidade[chave] = linha[5]
                    contagem += 1
        if contagem != metadados["linhas"]:
            raise ValueError(f"Contagem dimensional divergente em {nome}.")
    if (tabelas[FATO]["linhas"] != manifesto["registros"]
            or contagens["sim"] != manifesto["elegiveis_silhueta"]
            or contagens["nao"] != manifesto["fora_da_silhueta"]
            or set(contagens) - {"sim", "nao"} or limites != manifesto["limites_temporais"]):
        raise ValueError("Contagens, elegibilidade ou limites temporais divergentes no v3.")

    nome_v2 = origem.get("snapshot_v2", "")
    if not re.fullmatch(r"snapshot-[0-9a-f]{24}", nome_v2):
        raise ValueError("Identidade do snapshot v2 de origem inválida.")
    base = pasta.parent
    fonte_v2 = _verificar_caminho_local(base / nome_v2, base, "dir")
    manifesto_v2_path = _verificar_caminho_local(fonte_v2 / "manifesto.json", fonte_v2, "file")
    manifesto_v2 = ler_json(manifesto_v2_path)
    if (digest(manifesto_v2_path) != origem.get("sha256_manifesto_v2")
            or manifesto_v2.get("contrato") != CONTRATO
            or manifesto_v2.get("snapshot") != nome_v2
            or manifesto_v2.get("identidade_publicacao") != origem.get("identidade_v2")
            or set(manifesto_v2.get("tabelas", {})) != set(SCHEMAS)):
        raise ValueError("O manifesto de origem v2 não corresponde à proveniência do candidato.")
    validar_snapshot(fonte_v2, manifesto_v2)
    for nome in SCHEMAS:
        fonte_csv = _verificar_caminho_local(_arquivo(fonte_v2, nome), fonte_v2, "file")
        candidato_csv = _verificar_caminho_local(_arquivo(pasta, nome), pasta, "file")
        if nome not in {"DimCBO", "DimCNAE"}:
            if digest(fonte_csv) != digest(candidato_csv):
                raise ValueError(f"Tabela não enriquecida difere do snapshot v2: {nome}.")
            continue
        colunas_fonte, linhas_fonte = _ler_dimensao_candidata(fonte_csv, SCHEMAS[nome])
        colunas_candidato, linhas_candidato = _ler_dimensao_candidata(candidato_csv, SCHEMAS_V3[nome])
        mapa_fonte = {linha["Chave"]: linha for linha in linhas_fonte}
        mapa_candidato = {linha["Chave"]: linha for linha in linhas_candidato}
        if (set(mapa_fonte) != set(mapa_candidato)
                or any(any(mapa_candidato[chave][campo] != linha[campo] for campo in colunas_fonte)
                       for chave, linha in mapa_fonte.items())):
            raise ValueError(f"Atributos locais originais foram alterados em {nome}.")


def _referencias_registradas(raiz: Path, manifesto_path: Path):
    manifesto_path = manifesto_path.resolve(strict=True)
    cache = _verificar_caminho_local(raiz / "data/referencias-oficiais", raiz, "dir")
    if manifesto_path.parent != cache or not manifesto_path.name.startswith("manifesto-"):
        raise ValueError("O manifesto deve pertencer a data/referencias-oficiais.")
    verificador = Path(__file__).with_name("referencias_oficiais.py")
    validacao = subprocess.run(
        [sys.executable, str(verificador), "--armazenamento-local", str(cache), "--verificar"],
        cwd=raiz, capture_output=True, text=True, check=False,
    )
    if validacao.returncode:
        raise ValueError("A verificação das referências oficiais persistidas falhou.")
    dados = ler_json(manifesto_path)
    if dados.get("formato_manifesto") != 1 or not {"cbo", "cnae"}.issubset(dados.get("referencias", {})):
        raise ValueError("O manifesto persistente não contém CBO e CNAE registrados.")
    caminhos = {}
    for nome, destino in (("cbo", "cbo"), ("cnae", "cnae")):
        item = dados["referencias"][nome]
        relativo = Path(item.get("arquivo_local", ""))
        if relativo.is_absolute() or ".." in relativo.parts:
            raise ValueError("Caminho relativo inválido no registro de referências.")
        arquivo = _verificar_caminho_local(cache / relativo, cache, "file").resolve(strict=True)
        digest_esperado = item.get("sha256_bruto", "")
        if digest(arquivo).casefold() != digest_esperado.casefold():
            raise ValueError(f"SHA-256 divergente na referência registrada {nome.upper()}.")
        caminhos[destino] = arquivo
    procedencia = {
        "manifesto_registro": manifesto_path.name,
        "sha256_manifesto_registro": digest(manifesto_path),
        "cbo": dados["referencias"]["cbo"],
        "cnae": dados["referencias"]["cnae"],
    }
    return caminhos["cbo"], caminhos["cnae"], procedencia


def publicar_v3(raiz: Path, estrutura_cbo: Path | None = None,
                referencia_cnae_json: Path | None = None, *,
                manifesto_referencias: Path | None = None):
    """Serializa a geração v3 com o publicador CAT e mantém o ponteiro ativo intacto."""
    raiz = raiz.resolve()
    with bloqueio(Area(raiz / "data")):
        procedencia = None
        if manifesto_referencias is not None:
            if estrutura_cbo is not None or referencia_cnae_json is not None:
                raise ValueError("Use as referências registradas ou informe ambos os arquivos brutos, não ambos.")
            estrutura_cbo, referencia_cnae_json, procedencia = _referencias_registradas(raiz, manifesto_referencias)
        elif estrutura_cbo is None or referencia_cnae_json is None:
            raise ValueError("Informe o ZIP CBO e o JSON CNAE ou o manifesto local de referências registrado.")
        return _gerar_snapshot_v3(raiz, estrutura_cbo, referencia_cnae_json, procedencia)


def _gerar_snapshot_v3(raiz: Path, estrutura_cbo: Path, referencia_cnae_json: Path, procedencia=None):
    """Gera snapshot v3 enriquecido isolado; não cria nem modifica o ponteiro ativo.

    A entrada é o snapshot v2 já publicado. A saída é criada sob um identificador
    de versão próprio no diretório dimensional e pode ser avaliada antes de
    qualquer alteração do modelo ou da referência ativa.
    """
    from . import cbo_enriquecimento, cnae_referencia

    raiz = raiz.resolve()
    base = _verificar_caminho_local(raiz / "data/analitica/cat-dimensional", raiz, "dir")
    ponteiro = _verificar_caminho_local(base / "manifesto.json", base, "file")
    fonte = ler_json(ponteiro)
    if fonte.get("contrato") != CONTRATO:
        raise ValueError("A publicação v3 exige snapshot v2 ativo; nenhuma alteração foi realizada.")
    snapshot_v2 = _verificar_caminho_local(base / fonte["snapshot"], base, "dir")
    validar_snapshot(snapshot_v2, fonte)
    estrutura_cbo = estrutura_cbo.resolve(strict=True)
    referencia_cnae_json = referencia_cnae_json.resolve(strict=True)
    hash_fonte = digest(ponteiro)
    hash_cbo = cbo_enriquecimento.sha256(estrutura_cbo)
    hash_cnae = cnae_referencia.sha256(referencia_cnae_json)
    hashes_origem = {nome: digest(snapshot_v2 / f"{nome}.csv") for nome in SCHEMAS}
    identidade = hashlib.sha256(
        f"{CONTRATO_V3}\n{VERSAO_REGRAS_V3}\n{hash_fonte}\n{hash_cbo}\n{hash_cnae}".encode()
    ).hexdigest()
    destino = base / f"snapshot-v3-{identidade[:24]}"
    if destino.exists():
        manifesto = ler_json(_verificar_caminho_local(destino / "manifesto.json", destino, "file"))
        if (manifesto.get("identidade_publicacao") != identidade
                or manifesto.get("snapshot") != destino.name
                or manifesto.get("origem", {}).get("sha256_manifesto_v2") != hash_fonte
                or manifesto.get("referencias", {}).get("CBO", {}).get("sha256") != hash_cbo
                or manifesto.get("referencias", {}).get("CNAE", {}).get("sha256") != hash_cnae):
            raise ValueError("Identidade do snapshot v3 incompatível com as entradas.")
        validar_snapshot_v3(destino, manifesto)
        return destino, manifesto

    tabelas_cbo, contagens_cbo = cbo_enriquecimento.carregar_referencia(estrutura_cbo)
    classes_cnae = cnae_referencia.ler_classes(referencia_cnae_json)
    with tempfile.TemporaryDirectory(prefix=".preparacao-v3-", dir=base) as temp:
        pasta = Path(temp)
        for nome in SCHEMAS:
            (pasta / f"{nome}.csv").write_bytes((snapshot_v2 / f"{nome}.csv").read_bytes())

        cbo_cols_base, cbo_base = _ler_dimensao_candidata(
            snapshot_v2 / "DimCBO.csv", SCHEMAS["DimCBO"])
        cbo_enriquecidas = cbo_enriquecimento.registros_enriquecidos(cbo_base, tabelas_cbo)
        cbo_cols = list(SCHEMAS_V3["DimCBO"])
        cbo_por_chave = {linha["Chave"]: linha for linha in cbo_base}
        if (set(cbo_por_chave) != {linha["Chave"] for linha in cbo_enriquecidas}
                or any(set(linha) != set(cbo_cols) for linha in cbo_enriquecidas)
                or any(any(linha[campo] != cbo_por_chave[linha["Chave"]][campo] for campo in cbo_cols_base)
                       for linha in cbo_enriquecidas)):
            raise ValueError("Esquema de enriquecimento CBO incompatível com o contrato v3.")
        _gravar_dimensao_candidata(pasta / "DimCBO.csv", cbo_cols, cbo_enriquecidas)

        cnae_cols_base, cnae_base = _ler_dimensao_candidata(
            snapshot_v2 / "DimCNAE.csv", SCHEMAS["DimCNAE"])
        crosswalk = cnae_referencia.mapear_dimensao(cnae_base, classes_cnae)
        crosswalk_por_chave = {linha["chave_local"]: linha for linha in crosswalk}
        if len(crosswalk_por_chave) != len(cnae_base) or set(crosswalk_por_chave) != {l["Chave"] for l in cnae_base}:
            raise ValueError("Cobertura do crosswalk diverge das chaves locais CNAE.")
        cnae_extras = [campo for campo in crosswalk[0] if campo not in {"chave_local", "codigo_cnae_local"}]
        cnae_cols = list(SCHEMAS_V3["DimCNAE"])
        if crosswalk and any(set(linha) != {"chave_local", "codigo_cnae_local", *cnae_cols[4:]} for linha in crosswalk):
            raise ValueError("Esquema de crosswalk CNAE incompatível com o contrato v3.")
        cnae_enriquecidas = []
        for original in cnae_base:
            referencia = crosswalk_por_chave[original["Chave"]]
            if (original["cnae_codigo"] != referencia["codigo_cnae_local"]
                    or original["Chave"] != referencia["chave_local"]):
                raise ValueError("Código CNAE local alterado ou incompatível com a referência.")
            cnae_enriquecidas.append({**original, **{campo: referencia[campo] for campo in cnae_extras}})
        _gravar_dimensao_candidata(pasta / "DimCNAE.csv", cnae_cols, cnae_enriquecidas)

        for nome in SCHEMAS:
            if (digest(snapshot_v2 / f"{nome}.csv") != hashes_origem[nome]
                    or (nome not in {"DimCBO", "DimCNAE"}
                        and digest(pasta / f"{nome}.csv") != hashes_origem[nome])):
                raise ValueError(f"Tabela de origem mudou durante a preparação v3: {nome}.")
        if cbo_enriquecimento.sha256(estrutura_cbo) != hash_cbo or cnae_referencia.sha256(referencia_cnae_json) != hash_cnae:
            raise ValueError("Uma referência oficial mudou durante a preparação v3.")
        tabelas = {}
        for nome in SCHEMAS:
            colunas = SCHEMAS_V3[nome]
            with (pasta / f"{nome}.csv").open(encoding="utf-8-sig", newline="") as stream:
                contagem = sum(1 for _ in _ler_csv(stream, colunas))
            caminho = pasta / f"{nome}.csv"
            tabelas[nome] = {"colunas": list(colunas), "linhas": contagem,
                             "bytes": caminho.stat().st_size, "sha256": digest(caminho)}
        manifesto = {
            "contrato": CONTRATO_V3, "versao_regras": VERSAO_REGRAS_V3, "ativado": False,
            "identidade_publicacao": identidade, "snapshot": destino.name,
            "origem": {"sha256_manifesto_v2": hash_fonte, "snapshot_v2": snapshot_v2.name,
                       "identidade_v2": fonte["identidade_publicacao"],
                       "arquivos_dimensoes_originais": {
                           nome: digest(snapshot_v2 / f"{nome}.csv") for nome in ("DimCBO", "DimCNAE")}},
            "referencias": {
                "manifesto_registro": None if procedencia is None else {
                    "arquivo": procedencia["manifesto_registro"],
                    "sha256": procedencia["sha256_manifesto_registro"]},
                "CBO": {"arquivo": estrutura_cbo.name, "sha256": hash_cbo,
                        "fonte": None if procedencia is None else procedencia["cbo"].get("fonte"),
                        "coletado_em_utc": None if procedencia is None else procedencia["cbo"].get("coletado_em_utc"),
                        "registrado_em_utc": None if procedencia is None else procedencia["cbo"].get("registrado_em_utc"),
                        "edicao_declarada": "CBO2002", "regra": "código exato de ocupação; sem aproximação",
                        "quantidade_por_nivel": contagens_cbo},
                "CNAE": {"arquivo": referencia_cnae_json.name, "sha256": hash_cnae,
                         "fonte": None if procedencia is None else procedencia["cnae"].get("fonte"),
                         "coletado_em_utc": None if procedencia is None else procedencia["cnae"].get("coletado_em_utc"),
                         "registrado_em_utc": None if procedencia is None else procedencia["cnae"].get("registrado_em_utc"),
                         "url": cnae_referencia.URL_REFERENCIA, "edicao": cnae_referencia.EDICAO,
                         "regra": "chave local de quatro dígitos para prefixo único de classe oficial de cinco dígitos; sem inferir subclasse"},
            },
            "registros": fonte["registros"], "elegiveis_silhueta": fonte["elegiveis_silhueta"],
            "fora_da_silhueta": fonte["fora_da_silhueta"],
            "limites_temporais": fonte["limites_temporais"],
            "integridade": {"chaves_orfas": 0, "chaves_duplicadas": 0,
                            "tabelas_nao_enriquecidas_identicas": True},
            "tabelas": tabelas,
        }
        gravar_json(pasta / "manifesto.json", manifesto)
        validar_snapshot_v3(pasta, manifesto)
        if digest(ponteiro) != hash_fonte:
            raise ValueError("Ponteiro v2 mudou durante a geração do v3.")
        pasta.rename(destino)
    return destino, manifesto


def _identidade_v3_geografia(hash_manifesto_base, manifesto_geo):
    hashes_tabelas = manifesto_geo.get("tabelas", {})
    refs = manifesto_geo.get("origem", {}).get("referencias_uf", {})
    return hashlib.sha256((
        f"{CONTRATO_V3}\n{VERSAO_REGRAS_V3_GEO}\n{hash_manifesto_base}\n{manifesto_geo['identidade']}\n"
        f"{hashes_tabelas[FATO]['sha256']}\n{hashes_tabelas['DimUFEmpregador']['sha256']}\n"
        f"{hashes_tabelas['AuditoriaGeografiaUF']['sha256']}\n{refs['api_uf_sha256']}\n"
        f"{refs['dtb_zip_sha256']}\n{refs['dtb_ods_sha256']}\n"
    ).encode("utf-8")).hexdigest()


def _ler_manifesto_candidato_geo(candidato):
    caminho = _verificar_caminho_local(candidato / "manifesto.json", candidato, "file")
    manifesto = ler_json(caminho)
    obrigatorias = {"FatoCAT", "DimUFEmpregador", "AuditoriaGeografiaUF"}
    if (manifesto.get("contrato") != "cat-geografia-candidato-v2"
            or manifesto.get("estado") != "candidato_local_nao_promovido"
            or set(manifesto.get("tabelas", {})) != obrigatorias
            or manifesto.get("geografia", {}).get("dimensao_grupo") != "DimUFEmpregador"):
        raise ValueError("Candidato geográfico não corresponde ao contrato local v1.")
    return caminho, manifesto


def _validar_candidato_geo_para_base(raiz, base_v3, candidato, manifesto_base):
    from . import geografia_materializacao

    manifesto_path, manifesto_geo = _ler_manifesto_candidato_geo(candidato)
    if (manifesto_geo.get("registros") != manifesto_base["registros"]
            or manifesto_geo.get("origem", {}).get("snapshot_dimensional_base") != base_v3.name
            or manifesto_geo.get("origem", {}).get("manifesto_dimensional_base_sha256") != digest(base_v3 / "manifesto.json")
            or manifesto_geo.get("origem", {}).get("fato_base_sha256") != manifesto_base["tabelas"][FATO]["sha256"]
            or manifesto_geo.get("origem", {}).get("manifesto_v2_sha256") != manifesto_base["origem"]["sha256_manifesto_v2"]):
        raise ValueError("Candidato geográfico não foi produzido contra o snapshot v3 recebido.")
    hash_manifesto_geo = digest(manifesto_path)
    hashes_tabelas = {nome: digest(candidato / f"{nome}.csv") for nome in (
        FATO, "DimUFEmpregador", "AuditoriaGeografiaUF")}
    validacao = geografia_materializacao.validar_candidato(raiz, base_v3, candidato)
    if (not validacao.get("validado") or validacao.get("registros") != manifesto_base["registros"]
            or digest(manifesto_path) != hash_manifesto_geo
            or any(digest(candidato / f"{nome}.csv") != hash for nome, hash in hashes_tabelas.items())):
        raise ValueError("Validação independente ou estabilidade dos arquivos geográficos falhou.")
    return manifesto_path, manifesto_geo, hash_manifesto_geo, hashes_tabelas, validacao


def validar_snapshot_v3_geografia(pasta, manifesto):
    """Valida snapshot v3 unificado, trilha IBGE e vínculo linha a linha com a base v3."""
    tabelas = manifesto.get("tabelas", {})
    origem = manifesto.get("origem", {})
    refs = manifesto.get("referencias", {}).get("IBGE", {})
    manifesto_geo_relativo = origem.get("manifesto_geografia")
    try:
        manifesto_geo_path = _verificar_caminho_local(pasta / manifesto_geo_relativo, pasta, "file")
        hash_manifesto_geo = digest(manifesto_geo_path)
        manifesto_geo = ler_json(manifesto_geo_path)
        identidade_esperada = _identidade_v3_geografia(
            origem["sha256_manifesto_v3_base"], manifesto_geo)
    except (KeyError, TypeError, OSError, ValueError) as erro:
        raise ValueError("Proveniência geográfica do v3 incompleta ou insegura.") from erro
    if (manifesto.get("contrato") != CONTRATO_V3
            or manifesto.get("versao_regras") != VERSAO_REGRAS_V3_GEO
            or manifesto.get("ativado") is not False
            or manifesto.get("identidade_publicacao") != identidade_esperada
            or manifesto.get("snapshot") != f"snapshot-v3-{identidade_esperada[:24]}"
            or manifesto.get("integridade") != {"chaves_orfas": 0, "chaves_duplicadas": 0,
                                                "fato_base_preservada": True,
                                                "tabelas_base_preservadas": True,
                                                "originais_uf_em_auditoria_local": True}
            or set(tabelas) != set(SCHEMAS_V3_GEO)
            or any(tabelas[nome].get("colunas") != list(colunas) for nome, colunas in SCHEMAS_V3_GEO.items())
            or {item.name for item in pasta.iterdir()} != {
                "manifesto.json", manifesto_geo_relativo, *(f"{nome}.csv" for nome in SCHEMAS_V3_GEO)
            }):
        raise ValueError("Snapshot v3 com geografia fora do contrato.")

    manifesto_geo = ler_json(manifesto_geo_path)
    base_nome = origem.get("snapshot_v3_base", "")
    if not re.fullmatch(r"snapshot-v3-[0-9a-f]{24}", base_nome):
        raise ValueError("Nome do snapshot v3-base inválido.")
    base_dir = pasta.parent
    base_v3 = _verificar_caminho_local(base_dir / base_nome, base_dir, "dir")
    base_manifest_path = _verificar_caminho_local(base_v3 / "manifesto.json", base_v3, "file")
    manifesto_base = ler_json(base_manifest_path)
    try:
        refs_geo_origem = manifesto_geo["origem"]["referencias_uf"]
        identidade_geo = hashlib.sha256((
            f"{manifesto_geo['contrato']}\n{manifesto_base['identidade_publicacao']}\n"
            f"{manifesto_geo['origem']['manifesto_plano_sha256']}\n{refs_geo_origem['api_uf_sha256']}\n"
            f"{refs_geo_origem['dtb_zip_sha256']}\n"
        ).encode("utf-8")).hexdigest()
    except (KeyError, TypeError):
        raise ValueError("Identidade do candidato geográfico ou referências IBGE incompletas.")
    if (digest(base_manifest_path) != origem.get("sha256_manifesto_v3_base")
            or manifesto_base.get("identidade_publicacao") != origem.get("identidade_v3_base")
            or manifesto_base.get("versao_regras") != VERSAO_REGRAS_V3
            or manifesto_geo.get("origem", {}).get("snapshot_dimensional_base") != base_nome
            or manifesto_geo.get("origem", {}).get("manifesto_dimensional_base_sha256") != digest(base_manifest_path)
            or manifesto_geo.get("origem", {}).get("fato_base_sha256") != manifesto_base.get("tabelas", {}).get(FATO, {}).get("sha256")
            or manifesto_geo.get("origem", {}).get("manifesto_v2_sha256") != manifesto_base.get("origem", {}).get("sha256_manifesto_v2")
            or manifesto_base.get("contrato") != CONTRATO_V3
            or manifesto_geo.get("contrato") != "cat-geografia-candidato-v2"
            or manifesto_geo.get("identidade") != identidade_geo
            or origem.get("sha256_manifesto_geografia") != hash_manifesto_geo
            or origem.get("identidade_candidato_geografia") != manifesto_geo.get("identidade")):
        raise ValueError("Manifesto de geografia e snapshot v3-base divergem.")
    validar_snapshot_v3(base_v3, manifesto_base)

    geo_arquivo_meta = manifesto_geo.get("tabelas", {})
    if set(geo_arquivo_meta) != {FATO, "DimUFEmpregador", "AuditoriaGeografiaUF"}:
        raise ValueError("Esquema de tabelas do manifesto geográfico divergente.")
    for nome, colunas in SCHEMAS_V3_GEO.items():
        caminho = _verificar_caminho_local(_arquivo(pasta, nome), pasta, "file")
        metadados = tabelas[nome]
        if (metadados.get("colunas") != list(colunas)
                or metadados.get("bytes") != caminho.stat().st_size
                or metadados.get("sha256") != digest(caminho)):
            raise ValueError(f"Metadados/hash v3 geográfico divergente em {nome}.")
        if nome in geo_arquivo_meta:
            meta_geo = geo_arquivo_meta[nome]
            if (meta_geo.get("arquivo") != f"{nome}.csv"
                    or meta_geo.get("linhas") != metadados.get("linhas")
                    or (nome == FATO and meta_geo.get("sha256") != origem.get("sha256_fato_geografia_candidato"))
                    or (nome != FATO and meta_geo.get("sha256") != digest(caminho))):
                raise ValueError(f"A tabela {nome} diverge do candidato geográfico validado.")
        if nome in SCHEMAS_V3 and nome not in {FATO}:
            if digest(caminho) != digest(base_v3 / f"{nome}.csv"):
                raise ValueError(f"Dimensão existente alterada na integração geográfica: {nome}.")

    # O manifesto incorporado guarda somente metadados/agregados, não dados pessoais.
    validacao_geo = manifesto.get("validacao_geografia", {})
    if (manifesto_geo.get("privacidade", {}).get("campos_pessoais_persistidos") is not False
            or manifesto_geo.get("privacidade", {}).get("microdados_cat_publicos") is not False
            or manifesto_geo.get("correspondencia_individual", {}).get("nao_define_identidade_de_acidente_ou_trabalhador") is not True
            or manifesto_geo.get("correspondencia_individual", {}).get("transformacao_origem_reexecutada_linha_a_linha") is not True
            or validacao_geo.get("validado") is not True
            or validacao_geo.get("campos_bruto_plano_reconciliados_linha_a_linha") != manifesto_geo.get("correspondencia_individual", {}).get("campos_publicacao_plana_reconciliados")
            or validacao_geo.get("atributos_fato_anteriores_preservados_linha_a_linha") is not True
            or validacao_geo.get("chave_origem_composta_unica_por_ordem_validada") is not True
            or validacao_geo.get("dimensao_uf_reconciliada_com_ibge") is not True):
        raise ValueError("Declarações de privacidade ou validação geográfica ausentes.")
    hashes_ibge = refs.get("hashes", {})
    if (set(hashes_ibge) != {"api_uf_sha256", "dtb_zip_sha256", "dtb_ods_sha256"}
            or hashes_ibge != manifesto_geo.get("origem", {}).get("referencias_uf")
            or any(not re.fullmatch(r"[0-9a-f]{64}", str(hash_value)) for hash_value in hashes_ibge.values())):
        raise ValueError("Hashes das referências IBGE inválidos.")

    # Valida chaves e reconcilia fato, anatomia e rótulos de auditoria UF.
    chaves = {}
    elegibilidade = {}
    uf_por_chave = {}
    geo_status = Counter()
    limites = {campo: [None, None] for campo in SCHEMAS_V3_GEO[FATO][:2]}
    for nome in REFERENCIAS_V3_GEO:
        chave_set = set()
        with _arquivo(pasta, nome).open(encoding="utf-8-sig", newline="") as stream:
            for linha in _ler_csv(stream, SCHEMAS_V3_GEO[nome]):
                chave = linha[0]
                if not chave or chave in chave_set:
                    raise ValueError(f"Chave ausente/duplicada em {nome}.")
                chave_set.add(chave)
                if nome == "DimUFEmpregador":
                    uf_por_chave[chave] = dict(zip(SCHEMAS_V3_GEO[nome], linha))
                if nome == ANATOMIA:
                    elegibilidade[chave] = linha[5]
        chaves[nome] = chave_set

    from .geografia_integracao import _normalizar
    from .geografia_materializacao import ABSENTES

    nomes_uf = {_normalizar(linha["NomeUFOficial"]): chave
                for chave, linha in uf_por_chave.items()
                if linha["StatusCorrespondenciaUF"] == "Correspondência oficial"}
    recursos = {}
    with _arquivo(pasta, RECURSO).open(encoding="utf-8-sig", newline="") as recurso_stream:
        recursos = {linha[0]: linha[1] for linha in _ler_csv(recurso_stream, SCHEMAS_V3[RECURSO])}
    posicoes = set()
    status_uf = {chave: linha["StatusCorrespondenciaUF"] for chave, linha in uf_por_chave.items()}
    with _arquivo(pasta, FATO).open(encoding="utf-8-sig", newline="") as fato_stream, \
         _arquivo(pasta, "AuditoriaGeografiaUF").open(encoding="utf-8-sig", newline="") as auditoria_stream, \
         _arquivo(base_v3, FATO).open(encoding="utf-8-sig", newline="") as base_stream:
        fato_leitor = _ler_csv(fato_stream, SCHEMAS_V3_GEO[FATO])
        auditoria_leitor = _ler_csv(auditoria_stream, SCHEMAS_V3_GEO["AuditoriaGeografiaUF"])
        base_leitor = _ler_csv(base_stream, SCHEMAS_V3[FATO])
        for fato, auditoria, fato_base in zip(fato_leitor, auditoria_leitor, base_leitor, strict=True):
            fato_dict = dict(zip(SCHEMAS_V3_GEO[FATO], fato))
            auditoria_dict = dict(zip(SCHEMAS_V3_GEO["AuditoriaGeografiaUF"], auditoria))
            for dimensao, indice in REFERENCIAS_V3_GEO.items():
                coluna = SCHEMAS_V3_GEO[FATO][indice]
                if fato_dict[coluna] not in chaves[dimensao]:
                    raise ValueError(f"Chave órfã para {dimensao}.")
            if fato[:len(SCHEMAS_V3[FATO])] != fato_base:
                raise ValueError("Atributos fato preexistentes alterados pela integração geográfica.")
            posicao = auditoria_dict["posicao_linha_origem"]
            composto = (fato_dict["arquivo_origem"], posicao)
            if not posicao.isdigit() or int(posicao) < 1 or composto in posicoes:
                raise ValueError("Chave técnica arquivo/posição inválida ou duplicada.")
            posicoes.add(composto)
            estado = fato_dict["uf_empregador_key"]
            if (auditoria_dict["arquivo_origem"], auditoria_dict["posicao_linha_origem"]) != composto:
                raise ValueError("A trilha de auditoria UF não está alinhada à fato.")
            if recursos.get(auditoria_dict["arquivo_origem"]) != auditoria_dict["recurso_id"]:
                raise ValueError("Recurso da trilha de auditoria não corresponde a DimRecurso.")
            original_uf = _normalizar(auditoria_dict["uf_empregador_original"])
            chave_uf_esperada = AUSENTE if original_uf in ABSENTES else nomes_uf.get(original_uf, "§SEM_CORRESPONDENCIA§")
            if chave_uf_esperada != estado:
                raise ValueError("UF de origem, chave publicada e dimensão não reconciliam.")
            status_dim = status_uf.get(estado)
            if (status_dim is None or auditoria_dict["StatusCorrespondenciaUF"] != status_dim):
                raise ValueError("Status de UF diverge entre fato, auditoria e dimensão.")
            geo_status[status_dim] += 1
            for campo, valor in zip(limites, fato[:2]):
                if valor:
                    intervalo = limites[campo]
                    intervalo[0] = min(intervalo[0] or valor, valor)
                    intervalo[1] = max(intervalo[1] or valor, valor)
    esperado_status = manifesto_geo.get("geografia", {}).get("status_contagens", {})
    if (len(posicoes) != manifesto["registros"]
            or manifesto["registros"] != manifesto_base["registros"]
            or dict(geo_status) != esperado_status
            or manifesto.get("limites_temporais") != manifesto_base.get("limites_temporais")
            or manifesto.get("limites_temporais") != limites):
        raise ValueError("Contagens, posições, status ou limites geográficos não reconciliam.")


def publicar_v3_geografia(raiz: Path, base_v3: Path, candidato_geo: Path):
    """Compõe geografia no snapshot v3, validando o candidato e sem ativar ponteiros."""
    raiz = raiz.resolve()
    with bloqueio(Area(raiz / "data")):
        base_dimensional = _verificar_caminho_local(raiz / "data/analitica/cat-dimensional", raiz, "dir")
        base_v3 = _verificar_caminho_local(base_v3.absolute(), base_dimensional, "dir")
        manifesto_base_path = _verificar_caminho_local(base_v3 / "manifesto.json", base_v3, "file")
        manifesto_base = ler_json(manifesto_base_path)
        if (manifesto_base.get("contrato") != CONTRATO_V3
                or manifesto_base.get("versao_regras") != VERSAO_REGRAS_V3
                or manifesto_base.get("ativado") is not False):
            raise ValueError("A base precisa ser um snapshot v3 CBO/CNAE validado e inativo.")
        validar_snapshot_v3(base_v3, manifesto_base)
        pasta_temporarios = _verificar_caminho_local(raiz / "data/temporarios", raiz, "dir")
        candidato_geo = _verificar_caminho_local(candidato_geo.absolute(), pasta_temporarios, "dir")
        geo_manifest_path, manifesto_geo, hash_geo_manifest, hashes_geo_tabelas, validacao = \
            _validar_candidato_geo_para_base(raiz, base_v3, candidato_geo, manifesto_base)
        from . import geografia_integracao

        hash_base = digest(manifesto_base_path)
        hashes_ref = manifesto_geo["origem"]["referencias_uf"]
        identidade = _identidade_v3_geografia(hash_base, manifesto_geo)
        destino = base_dimensional / f"snapshot-v3-{identidade[:24]}"
        if destino.exists():
            manifesto = ler_json(_verificar_caminho_local(destino / "manifesto.json", destino, "file"))
            if (manifesto.get("identidade_publicacao") != identidade
                    or manifesto.get("origem", {}).get("sha256_manifesto_v3_base") != hash_base
                    or manifesto.get("origem", {}).get("sha256_manifesto_geografia") != hash_geo_manifest):
                raise ValueError("Identidade do snapshot v3 geográfico incompatível com suas entradas.")
            validar_snapshot_v3_geografia(destino, manifesto)
            return destino, manifesto

        with tempfile.TemporaryDirectory(prefix=".preparacao-v3-geo-", dir=base_dimensional) as temp:
            pasta = Path(temp)
            for nome in SCHEMAS_V3:
                origem = _verificar_caminho_local(base_v3 / f"{nome}.csv", base_v3, "file")
                if nome != FATO:
                    (pasta / f"{nome}.csv").write_bytes(origem.read_bytes())
            fato_candidato = _verificar_caminho_local(candidato_geo / f"{FATO}.csv", candidato_geo, "file")
            if digest(fato_candidato) != hashes_geo_tabelas[FATO]:
                raise ValueError("FatoCAT geográfica mudou antes da projeção final.")
            with fato_candidato.open(encoding="utf-8-sig", newline="") as entrada, \
                 (pasta / f"{FATO}.csv").open("w", encoding="utf-8", newline="") as saida:
                leitor = csv.reader(entrada, delimiter=";", strict=True)
                if next(leitor, None) != list(SCHEMA_FATO_CANDIDATO_GEO):
                    raise ValueError("Esquema FatoCAT do candidato geográfico inesperado.")
                escritor = csv.writer(saida, delimiter=";", lineterminator="\r\n")
                escritor.writerow(SCHEMAS_V3_GEO[FATO])
                for linha in leitor:
                    if len(linha) != len(SCHEMA_FATO_CANDIDATO_GEO):
                        raise ValueError("Largura FatoCAT candidata divergente.")
                    escritor.writerow([*linha[:len(SCHEMAS_V3[FATO])], linha[-1]])
            for nome in ("DimUFEmpregador", "AuditoriaGeografiaUF"):
                origem = _verificar_caminho_local(candidato_geo / f"{nome}.csv", candidato_geo, "file")
                if digest(origem) != hashes_geo_tabelas[nome]:
                    raise ValueError(f"Tabela geográfica mudou antes da cópia: {nome}.")
                (pasta / f"{nome}.csv").write_bytes(origem.read_bytes())
            (pasta / "manifesto-geografia.json").write_bytes(geo_manifest_path.read_bytes())

            tabelas = {}
            for nome, colunas in SCHEMAS_V3_GEO.items():
                caminho = pasta / f"{nome}.csv"
                with caminho.open(encoding="utf-8-sig", newline="") as stream:
                    contagem = sum(1 for _ in _ler_csv(stream, colunas))
                tabelas[nome] = {"colunas": list(colunas), "linhas": contagem,
                                 "bytes": caminho.stat().st_size, "sha256": digest(caminho)}
            manifesto = {
                "contrato": CONTRATO_V3, "versao_regras": VERSAO_REGRAS_V3_GEO,
                "ativado": False, "identidade_publicacao": identidade, "snapshot": destino.name,
                "origem": {
                    "snapshot_v3_base": base_v3.name, "sha256_manifesto_v3_base": hash_base,
                    "identidade_v3_base": manifesto_base["identidade_publicacao"],
                    "snapshot_v2": manifesto_base["origem"]["snapshot_v2"],
                    "sha256_manifesto_v2": manifesto_base["origem"]["sha256_manifesto_v2"],
                    "identidade_v2": manifesto_base["origem"]["identidade_v2"],
                    "sha256_manifesto_geografia": hash_geo_manifest,
                    "identidade_candidato_geografia": manifesto_geo["identidade"],
                    "sha256_fato_geografia_candidato": hashes_geo_tabelas[FATO],
                    "manifesto_geografia": "manifesto-geografia.json",
                },
                "referencias": {
                    "CBO": manifesto_base["referencias"]["CBO"],
                    "CNAE": manifesto_base["referencias"]["CNAE"],
                    "IBGE": {"edicao_dtb": "DTB 2025", "url_dtb": geografia_integracao.DTB_URL,
                             "url_api_uf": geografia_integracao.API_UF_URL,
                             "hashes": hashes_ref},
                },
                "geografia": manifesto_geo["geografia"],
                "validacao_geografia": validacao,
                "registros": manifesto_base["registros"],
                "elegiveis_silhueta": manifesto_base["elegiveis_silhueta"],
                "fora_da_silhueta": manifesto_base["fora_da_silhueta"],
                "limites_temporais": manifesto_base["limites_temporais"],
                "integridade": {"chaves_orfas": 0, "chaves_duplicadas": 0,
                                "fato_base_preservada": True, "tabelas_base_preservadas": True,
                                "originais_uf_em_auditoria_local": True},
                "tabelas": tabelas,
            }
            gravar_json(pasta / "manifesto.json", manifesto)
            validar_snapshot_v3_geografia(pasta, manifesto)
            if digest(manifesto_base_path) != hash_base or digest(geo_manifest_path) != hash_geo_manifest:
                raise ValueError("Manifestos de origem mudaram durante a publicação v3 geográfica.")
            pasta.rename(destino)
        return destino, manifesto


def publicar(raiz: Path):
    raiz = raiz.resolve()
    area = Area(raiz / "data")
    base = _verificar_caminho_local(raiz / "data/analitica/cat-dimensional", raiz, "dir")
    plana = raiz / "data/analitica/cat"
    ponteiro_plano = _verificar_caminho_local(plana / "manifesto.json", raiz, "file")
    base.mkdir(parents=True, exist_ok=True)
    ponteiro = _verificar_caminho_local(base / "manifesto.json", base, "file")
    with bloqueio(area):
        origem_sha = digest(ponteiro_plano)
        fonte = ler_json(ponteiro_plano)
        identidade = _identidade(origem_sha)
        destino = _verificar_caminho_local(base / f"snapshot-{identidade[:24]}", base, "dir")
        if destino.exists():
            manifesto = ler_json(_verificar_caminho_local(destino / "manifesto.json", destino, "file"))
            if (manifesto["identidade_publicacao"] != identidade or manifesto["snapshot"] != destino.name
                    or manifesto["origem"]["sha256"] != origem_sha
                    or manifesto["origem"]["identidade"] != fonte["identidade_publicacao"]
                    or manifesto["recursos"] != fonte["recursos"]
                    or any(manifesto[c] != fonte[c] for c in ("registros", "elegiveis_silhueta", "fora_da_silhueta"))):
                raise ValueError("Identidade dimensional incompatível com a origem.")
            validar_snapshot(destino, manifesto)
        else:
            validar_publicacao(raiz, fonte)
            with tempfile.TemporaryDirectory(prefix=".preparacao-", dir=base) as temp:
                pasta = Path(temp)
                origem = plana / fonte["diretorio_csv"]
                linhas, limites = _materializar(pasta, origem, fonte)
                if any(digest(origem / item["nome"]) != item["sha256"] for item in fonte["arquivos"]):
                    raise ValueError("CSV plano mudou durante a materialização.")
                manifesto = {
                    "contrato": CONTRATO, "versao_regras": CONTRATO, "politica": POLITICA,
                    "identidade_publicacao": identidade, "snapshot": destino.name,
                    "origem": {"sha256": origem_sha, "identidade": fonte["identidade_publicacao"],
                               "versao_regras": fonte["versao_regras_origem"]},
                    "recursos": fonte["recursos"],
                    **{c: fonte[c] for c in ("registros", "elegiveis_silhueta", "fora_da_silhueta")},
                    "limites_temporais": limites,
                    "integridade": {"chaves_orfas": 0, "chaves_duplicadas": 0},
                    "tabelas": {nome: {"colunas": list(SCHEMAS[nome]), "linhas": n,
                                       "bytes": _arquivo(pasta, nome).stat().st_size,
                                       "sha256": digest(_arquivo(pasta, nome))}
                                for nome, n in linhas.items()},
                }
                gravar_json(pasta / "manifesto.json", manifesto)
                validar_snapshot(pasta, manifesto)
                pasta.rename(destino)
        if digest(ponteiro_plano) != origem_sha:
            raise ValueError("Ponteiro plano mudou durante a publicação dimensional.")
        if not ponteiro.exists() or ler_json(ponteiro) != manifesto:
            gravar_json(ponteiro, manifesto)
        return destino, manifesto


def main(argv=None):
    """CLI para gerar apenas v3 versionado e inativo a partir de referências registradas."""
    parser = argparse.ArgumentParser(description="Publicação dimensional CAT versionada.")
    comandos = parser.add_subparsers(dest="comando", required=True)
    v3 = comandos.add_parser(
        "publicar-v3", help="gera snapshot v3 separado sem ativar nem configurar o Power BI"
    )
    v3.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2],
                    help="raiz do projeto (padrão: raiz deste módulo)")
    v3.add_argument("--manifesto-referencias", type=Path, required=True,
                    help="manifesto CBO/CNAE persistido em data/referencias-oficiais")
    v3_geo = comandos.add_parser(
        "publicar-v3-geografia", help="integra candidato UF validado em v3, sem ativar nem configurar o Power BI"
    )
    v3_geo.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2],
                        help="raiz do projeto (padrão: raiz deste módulo)")
    v3_geo.add_argument("--base-v3", required=True,
                        help="nome do snapshot v3 CBO/CNAE imutável em data/analitica/cat-dimensional")
    v3_geo.add_argument("--candidato-geografia", type=Path, required=True,
                        help="diretório candidato geográfico validado em data/temporarios")
    args = parser.parse_args(argv)
    try:
        if args.comando == "publicar-v3-geografia":
            raiz = args.raiz.resolve()
            base = raiz / "data/analitica/cat-dimensional" / args.base_v3
            candidato = args.candidato_geografia
            if not candidato.is_absolute():
                candidato = raiz / candidato
            destino, manifesto = publicar_v3_geografia(raiz, base, candidato)
        else:
            destino, manifesto = publicar_v3(args.raiz, manifesto_referencias=args.manifesto_referencias)
    except (OSError, ValueError, zipfile.BadZipFile, csv.Error, subprocess.SubprocessError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "snapshot-v3-gerado",
        "ativado": manifesto["ativado"],
        "snapshot": destino.name,
        "identidade_publicacao": manifesto["identidade_publicacao"],
        "versao_regras": manifesto["versao_regras"],
        "registros": manifesto["registros"],
        "linhas_dim_cbo": manifesto["tabelas"]["DimCBO"]["linhas"],
        "linhas_dim_cnae": manifesto["tabelas"]["DimCNAE"]["linhas"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
