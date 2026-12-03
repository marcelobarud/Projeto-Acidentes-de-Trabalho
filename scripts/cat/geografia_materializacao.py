"""Gera, isoladamente, um candidato dimensional UF/região para composição B.

Não altera ponteiros, snapshots ativos ou PBIP. A saída fica em data/temporarios.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import shutil
import tempfile
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path

try:
    from .geografia_integracao import _ler_uf_api, _normalizar, _decodificar_csv, COMPETENCIAS_B, MINIMO_CELULA
except ImportError:
    from geografia_integracao import _ler_uf_api, _normalizar, _decodificar_csv, COMPETENCIAS_B, MINIMO_CELULA
try:
    from .transformacao import _clean, _data, _age_band, _anatomia, _GRUPOS_VISUAIS
except ImportError:
    from transformacao import _clean, _data, _age_band, _anatomia, _GRUPOS_VISUAIS


CONTRATO = "cat-geografia-candidato-v2"
AUSENTE = "§AUSENTE§"
SEM_CORRESPONDENCIA = "§SEM_CORRESPONDENCIA§"
DIM_UF = "DimUFEmpregador"
PONTEIRO_PLANO = Path("data/analitica/cat/manifesto.json")
MANIFESTO_INTEGRAL = Path("data/qualidade/cat/manifesto.json")
MANIFESTO_CENARIOS = Path("data/qualidade/cat/simulacao-cenarios-2026.json")
REFERENCIA_UF = Path("data/referencias-oficiais/ibge-dtb-2025/localidades-estados.json")
REFERENCIA_DTB_ZIP = Path("data/referencias-oficiais/ibge-dtb-2025/DTB_2025.zip")
REFERENCIA_DTB_ODS = Path("data/referencias-oficiais/ibge-dtb-2025/RELATORIO_DTB_BRASIL_2025_MUNICIPIOS.ods")
COLUNAS_FATO_NOVAS = ("posicao_linha_origem", "uf_empregador_key")
COLUNAS_DIM_UF = (
    "Chave", "CodigoIBGE_UF", "SiglaUF", "NomeUFOficial", "RegiaoBrasileira", "StatusCorrespondenciaUF",
)
COLUNAS_AUDITORIA = (
    "arquivo_origem", "recurso_id", "posicao_linha_origem", "uf_empregador_original", "StatusCorrespondenciaUF",
)
ABSENTES = {"", "-", "zerado", "ignorado", "nao informado", "nao informada", "0000", "000000"}
MAPPINGS_FATO = {
    "tipo_acidente_key": ("DimTipoAcidente", "tipo_acidente_original"),
    "cnae_key": ("DimCNAE", "cnae_codigo"),
    "cbo_key": ("DimCBO", "cbo_codigo"),
    "sexo_key": ("DimSexo", "sexo_original"),
    "faixa_etaria_key": ("DimFaixaEtaria", "faixa_etaria_na_ocorrencia"),
    "natureza_lesao_key": ("DimNaturezaLesao", "natureza_lesao_original"),
    "agente_causador_key": ("DimAgenteCausador", "agente_causador_original"),
}
CAMPOS_PROJECAO_B = (
    "recurso_id", "posicao_linha_origem", "competencia_nominal", "data_acidente", "data_emissao_cat",
    "tipo_acidente_original", "grupo_anatomico", "subregiao_anatomica", "status_mapeamento_anatomico",
    "regiao_visualizavel", "sexo_original", "faixa_etaria_na_ocorrencia", "cnae_codigo", "cbo_codigo",
    "natureza_lesao_original", "agente_causador_original", "indicador_obito_acidente", "parte_corpo_original",
)


def _sha256_arquivo(caminho: Path) -> str:
    sha = hashlib.sha256()
    with caminho.open("rb") as stream:
        for bloco in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(bloco)
    return sha.hexdigest()


def _contar_registros_csv(caminho: Path) -> int:
    with caminho.open("r", encoding="utf-8", newline="") as stream:
        leitor = csv.reader(stream, delimiter=";", strict=True)
        next(leitor, None)
        return sum(1 for _ in leitor)


def _ler_json(caminho: Path) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


def _chave(valor: str) -> str:
    if not valor.strip():
        return AUSENTE
    if valor in {AUSENTE, SEM_CORRESPONDENCIA}:
        raise ValueError("Valor fonte colide com uma chave reservada.")
    return valor


def _chave_anatomica(registro: dict) -> str:
    identidade = (
        registro["parte_corpo_original"], registro["grupo_anatomico"],
        registro["subregiao_anatomica"], registro["status_mapeamento_anatomico"],
        registro["regiao_visualizavel"],
    )
    serializada = json.dumps(identidade, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return str(int.from_bytes(hashlib.sha256(serializada).digest()[:4], "big"))


def _mapa_dimensao(base: Path, manifesto_v3: dict, nome: str, campo_origem: str) -> dict[str, str]:
    arquivo = base / f"{nome}.csv"
    esperado = manifesto_v3["tabelas"][nome]
    if _sha256_arquivo(arquivo) != esperado["sha256"]:
        raise ValueError(f"Hash divergente na dimensão-base {nome}.")
    mapa = {}
    with arquivo.open("r", encoding="utf-8", newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=";", strict=True)
        if leitor.fieldnames is None or "Chave" not in leitor.fieldnames or campo_origem not in leitor.fieldnames:
            raise ValueError(f"Esquema inesperado em {nome}.")
        for registro in leitor:
            campo = registro[campo_origem]
            chave = AUSENTE if not campo.strip() else campo
            if chave in mapa or registro["Chave"] != chave:
                raise ValueError(f"Chave natural duplicada ou divergente em {nome}.")
            mapa[chave] = registro["Chave"]
    if len(mapa) != esperado["linhas"]:
        raise ValueError(f"Contagem divergente em {nome}.")
    return mapa


def _mapa_anatomia(base: Path, manifesto_v3: dict) -> dict[tuple[str, ...], str]:
    nome = "DimAnatomia"
    arquivo = base / f"{nome}.csv"
    esperado = manifesto_v3["tabelas"][nome]
    if _sha256_arquivo(arquivo) != esperado["sha256"]:
        raise ValueError("Hash divergente em DimAnatomia.")
    campos = ("parte_corpo_original", "grupo_anatomico", "subregiao_anatomica",
              "status_mapeamento_anatomico", "regiao_visualizavel")
    mapa = {}
    with arquivo.open("r", encoding="utf-8", newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=";", strict=True)
        for registro in leitor:
            identidade = tuple(registro[campo] for campo in campos)
            if identidade in mapa:
                raise ValueError("Identidade anatômica duplicada na dimensão-base.")
            mapa[identidade] = registro["Chave"]
    if len(mapa) != esperado["linhas"]:
        raise ValueError("Contagem divergente em DimAnatomia.")
    return mapa


def _esperado_fato(registro: dict, arquivo_origem: str, fact_cols: list[str],
                   mapas: dict[str, dict], anatomia: dict[tuple[str, ...], str]) -> list[str]:
    identidade_anatomica = tuple(registro[c] for c in (
        "parte_corpo_original", "grupo_anatomico", "subregiao_anatomica",
        "status_mapeamento_anatomico", "regiao_visualizavel",
    ))
    valores = {
        "data_acidente": registro["data_acidente"],
        "data_emissao_cat": registro["data_emissao_cat"],
        "indicador_obito_acidente": registro["indicador_obito_acidente"],
        "arquivo_origem": arquivo_origem,
        "chave_anatomica": anatomia.get(identidade_anatomica),
    }
    if valores["chave_anatomica"] is None:
        raise ValueError("Registro analítico sem identidade na DimAnatomia-base.")
    for coluna_fato, (dimensao, campo_origem) in MAPPINGS_FATO.items():
        valor = registro[campo_origem]
        lookup = AUSENTE if not valor.strip() else valor
        chave = mapas[dimensao].get(lookup)
        if chave is None:
            raise ValueError(f"Registro analítico sem chave em {dimensao}.")
        valores[coluna_fato] = chave
    try:
        return [valores[campo] for campo in fact_cols]
    except KeyError as erro:
        raise ValueError(f"Coluna fato fora do contrato v3: {erro.args[0]}.") from erro


def _classificar_uf(original: str, estados_nome: dict[str, dict]) -> tuple[str, dict, str]:
    chave = _chave(original)
    normalizado = _normalizar(original)
    if normalizado in ABSENTES:
        return AUSENTE, {}, "Ausente"
    estado = estados_nome.get(normalizado)
    if estado:
        return estado["codigo_uf"], estado, "Correspondência oficial"
    return SEM_CORRESPONDENCIA, {}, "Sem correspondência"


def _projetar_linha_fonte(row: list[str], recurso_id: str, competencia: str, ordinal: int) -> dict[str, str]:
    """Reexecuta em memória os campos analíticos a partir das colunas CAT de origem."""
    if len(row) != 27:
        raise ValueError("Largura do leiaute CAT inválida ao reconstruir a projeção.")
    agente = _clean(row[0])
    cnae = _clean(row[6])
    if cnae == "0000":
        cnae = ""
    parte = _clean(row[15])
    anatomia = _anatomia(parte)
    data_ocorrencia = _data(row[22], Counter())[0]
    data_emissao = _data(row[24], Counter())[0]
    data_nascimento = _data(row[23], Counter())[0]
    faixa = _age_band(data_nascimento, data_ocorrencia, Counter())
    return {
        "recurso_id": recurso_id,
        "posicao_linha_origem": str(ordinal),
        "competencia_nominal": competencia,
        "data_acidente": data_ocorrencia,
        "data_emissao_cat": data_emissao,
        "tipo_acidente_original": _clean(row[17]),
        "grupo_anatomico": anatomia[0],
        "subregiao_anatomica": anatomia[1],
        "status_mapeamento_anatomico": anatomia[2],
        "regiao_visualizavel": "sim" if anatomia[0] in _GRUPOS_VISUAIS else "nao",
        "sexo_original": _clean(row[16]),
        "faixa_etaria_na_ocorrencia": faixa,
        "cnae_codigo": cnae,
        "cbo_codigo": _clean(row[2]),
        "natureza_lesao_original": _clean(row[13]),
        "agente_causador_original": agente,
        "indicador_obito_acidente": _clean(row[11]),
        "parte_corpo_original": parte,
    }


def _validar_projecao_fonte(row: list[str], plana: dict[str, str], recurso_id: str,
                            competencia: str, ordinal: int) -> None:
    """Compara todos os campos da publicação plana com projeção refeita do bruto."""
    projetada = _projetar_linha_fonte(row, recurso_id, competencia, ordinal)
    divergentes = [campo for campo in CAMPOS_PROJECAO_B if plana.get(campo) != projetada[campo]]
    if divergentes:
        # Não incluir valores de origem na mensagem: campos podem ser pessoais/sensíveis.
        raise ValueError(f"Projeção bruto/plano divergente em {competencia}, ordinal {ordinal}: "
                         f"campos {', '.join(divergentes)}.")


def _geometadados(raiz: Path) -> dict:
    uf_path = raiz / REFERENCIA_UF
    dtb_zip = raiz / REFERENCIA_DTB_ZIP
    dtb_ods = raiz / REFERENCIA_DTB_ODS
    for caminho in (uf_path, dtb_zip, dtb_ods):
        if not caminho.is_file():
            raise FileNotFoundError(f"Referência geográfica local ausente: {caminho}.")
    return {
        "api_uf_sha256": _sha256_arquivo(uf_path),
        "dtb_zip_sha256": _sha256_arquivo(dtb_zip),
        "dtb_ods_sha256": _sha256_arquivo(dtb_ods),
    }


def materializar(raiz: Path, base_v3: Path, destino: Path | None = None) -> dict:
    raiz = raiz.resolve()
    base_v3 = base_v3.resolve()
    temporarios = (raiz / "data/temporarios").resolve()
    if not base_v3.is_relative_to((raiz / "data/analitica/cat-dimensional").resolve()):
        raise ValueError("O candidato-base deve estar dentro de cat-dimensional.")
    if destino is not None:
        destino = destino.resolve()
        if not destino.is_relative_to(temporarios):
            raise ValueError("A saída candidata deve permanecer dentro de data/temporarios.")

    flat_pointer_path = raiz / PONTEIRO_PLANO
    flat_pointer = _ler_json(flat_pointer_path)
    if flat_pointer.get("politica") != "B-2026-v1" or flat_pointer.get("cenario") != "B":
        raise ValueError("A publicação plana não corresponde à composição B homologada.")
    flat_manifest_hash = _sha256_arquivo(flat_pointer_path)
    flat_snapshot = raiz / "data/analitica/cat" / flat_pointer["diretorio_csv"]
    quality_manifest_path = raiz / MANIFESTO_INTEGRAL
    quality_manifest = _ler_json(quality_manifest_path)
    cenarios = _ler_json(raiz / MANIFESTO_CENARIOS)
    cenario_b = cenarios["cenarios"]["B"]
    if (flat_pointer.get("registros") != 624852 or cenario_b.get("registros") != 624852
            or set(cenario_b.get("registros_por_recurso_nominal", {})) != set(COMPETENCIAS_B)):
        raise ValueError("As contagens ou competências da composição B divergiram.")
    base_manifest_path = base_v3 / "manifesto.json"
    base_manifest = _ler_json(base_manifest_path)
    base_manifest_sha = _sha256_arquivo(base_manifest_path)
    if (base_manifest.get("contrato") != "cat-dimensional-v3" or base_manifest.get("ativado") is not False
            or base_manifest.get("registros") != 624852 or base_manifest.get("identidade_publicacao") is None):
        raise ValueError("Candidato-base v3 ausente, ativado ou incompatível.")
    source_v2_name = base_manifest["origem"]["snapshot_v2"]
    source_v2 = raiz / "data/analitica/cat-dimensional" / source_v2_name
    source_v2_manifest_path = source_v2 / "manifesto.json"
    if _sha256_arquivo(source_v2_manifest_path) != base_manifest["origem"]["sha256_manifesto_v2"]:
        raise ValueError("Manifesto v2 de origem não confere com o candidato v3.")
    source_v2_manifest = _ler_json(source_v2_manifest_path)
    if (base_manifest["tabelas"]["FatoCAT"]["sha256"] != source_v2_manifest["tabelas"]["FatoCAT"]["sha256"]
            or not base_manifest["integridade"].get("tabelas_nao_enriquecidas_identicas")):
        raise ValueError("A fato v3 não é idêntica à fato v2 de origem.")
    fact_file = base_v3 / "FatoCAT.csv"
    if _sha256_arquivo(fact_file) != base_manifest["tabelas"]["FatoCAT"]["sha256"]:
        raise ValueError("Hash da fato candidata-base divergente.")

    recursos_flat = {r["competencia_nominal"]: r for r in flat_pointer["recursos"]}
    arquivos_flat = {
        item["nome"].removeprefix("CAT-").removesuffix(".csv"): item
        for item in flat_pointer["arquivos"]
    }
    recursos_raw = {r["competencia"]: r for r in quality_manifest["recursos"] if r.get("status") == "processado"}
    contagens_esperadas = cenario_b["registros_por_recurso_nominal"]
    for competencia in COMPETENCIAS_B:
        if (recursos_flat.get(competencia, {}).get("registros") != contagens_esperadas[competencia]
                or recursos_raw.get(competencia, {}).get("processados") != contagens_esperadas[competencia]):
            raise ValueError(f"Recursos B não reconciliam em {competencia}.")
    if (len({recursos_raw[mes]["recurso"] for mes in COMPETENCIAS_B}) != len(COMPETENCIAS_B)
            or len({arquivos_flat[mes]["nome"] for mes in COMPETENCIAS_B}) != len(COMPETENCIAS_B)):
        raise ValueError("Resource IDs ou nomes de arquivo B não são únicos.")

    uf_path = raiz / REFERENCIA_UF
    estados, metadados_uf = _ler_uf_api(uf_path)
    estados_nome = {_normalizar(v["nome_uf"]): v for v in estados.values()}
    if len(estados) != 27 or len(estados_nome) != 27:
        raise ValueError("Domínio de UF oficial incompleto ou ambíguo.")
    geometadados = _geometadados(raiz)

    fact_cols = base_manifest["tabelas"]["FatoCAT"]["colunas"]
    if flat_pointer.get("colunas") != list(CAMPOS_PROJECAO_B):
        raise ValueError("Campos da publicação plana não correspondem à projeção B validável.")
    if fact_cols != ["data_acidente", "data_emissao_cat", "indicador_obito_acidente", "arquivo_origem",
                     "chave_anatomica", "tipo_acidente_key", "cnae_key", "cbo_key", "sexo_key",
                     "faixa_etaria_key", "natureza_lesao_key", "agente_causador_key"]:
        raise ValueError("Esquema fato v3 inesperado.")
    mapas = {}
    for coluna_fato, (dimensao, campo_origem) in MAPPINGS_FATO.items():
        mapas[dimensao] = _mapa_dimensao(base_v3, base_manifest, dimensao, campo_origem)
    mapa_anatomia = _mapa_anatomia(base_v3, base_manifest)

    refs = _geometadados(raiz)
    identidade_origem = (
        f"{CONTRATO}\n{base_manifest['identidade_publicacao']}\n{flat_manifest_hash}\n"
        f"{refs['api_uf_sha256']}\n{refs['dtb_zip_sha256']}\n"
    ).encode("utf-8")
    identidade = hashlib.sha256(identidade_origem).hexdigest()
    if destino is None:
        destino = temporarios / f"candidato-geografia-b-{identidade[:12]}"
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        raise FileExistsError(f"Saída já existe; informe outro destino sem sobrescrever: {destino}.")

    estados_por_chave = {codigo: {
        "Chave": codigo,
        "CodigoIBGE_UF": codigo,
        "SiglaUF": registro["sigla"],
        "NomeUFOficial": registro["nome_uf"],
        "RegiaoBrasileira": registro["regiao_brasileira"],
        "StatusCorrespondenciaUF": "Correspondência oficial",
    } for codigo, registro in estados.items()}
    estados_por_chave[AUSENTE] = {"Chave": AUSENTE, "CodigoIBGE_UF": "", "SiglaUF": "",
                                  "NomeUFOficial": "Sem informação", "RegiaoBrasileira": "",
                                  "StatusCorrespondenciaUF": "Ausente"}
    estados_por_chave[SEM_CORRESPONDENCIA] = {"Chave": SEM_CORRESPONDENCIA, "CodigoIBGE_UF": "",
                                               "SiglaUF": "", "NomeUFOficial": "Sem correspondência",
                                               "RegiaoBrasileira": "", "StatusCorrespondenciaUF": "Sem correspondência"}
    resumo_status = Counter()
    hash_ordem = hashlib.sha256()
    rows_total = 0
    fact_reader = None
    tmpdir = Path(tempfile.mkdtemp(prefix=".geografia-candidato-", dir=destino.parent))
    try:
        fato_out = tmpdir / "FatoCAT.csv"
        audit_out = tmpdir / "AuditoriaGeografiaUF.csv"
        with fact_file.open("r", encoding="utf-8", newline="") as fact_in, \
             fato_out.open("w", encoding="utf-8", newline="") as fact_stream, \
             audit_out.open("w", encoding="utf-8", newline="") as audit_stream:
            fact_reader = csv.reader(fact_in, delimiter=";", strict=True)
            if next(fact_reader, None) != fact_cols:
                raise ValueError("Cabeçalho da fato v3 diverge do manifesto.")
            fact_writer = csv.writer(fact_stream, delimiter=";", lineterminator="\r\n")
            fact_writer.writerow([*fact_cols, *COLUNAS_FATO_NOVAS])
            audit_writer = csv.writer(audit_stream, delimiter=";", lineterminator="\r\n")
            audit_writer.writerow(COLUNAS_AUDITORIA)

            for competencia in COMPETENCIAS_B:
                flat_resource = {**recursos_flat[competencia], **arquivos_flat[competencia]}
                raw_resource = recursos_raw[competencia]
                flat_file = flat_snapshot / flat_resource["nome"]
                if _sha256_arquivo(flat_file) != flat_resource["sha256"]:
                    raise ValueError(f"Hash da publicação plana divergente em {competencia}.")
                raw_zip_path = raiz / "data" / raw_resource["arquivo_bruto"]
                if _sha256_arquivo(raw_zip_path) != raw_resource["sha256"]:
                    raise ValueError(f"Hash do ZIP bruto divergente em {competencia}.")
                with zipfile.ZipFile(raw_zip_path) as raw_zip:
                    csv_members = [nome for nome in raw_zip.namelist() if nome.lower().endswith(".csv")]
                    if len(csv_members) != 1:
                        raise ValueError(f"Esperado um CSV no ZIP bruto de {competencia}.")
                    raw_text, _ = _decodificar_csv(raw_zip.read(csv_members[0]))
                raw_reader = csv.reader(io.StringIO(raw_text, newline=""), delimiter=";", strict=True)
                raw_header = next(raw_reader, None)
                if (raw_header is None or len(raw_header) != 27 or raw_header[19] != "UF Munic. Empregador"
                        or raw_header[18] != "UF  Munic.  Acidente"):
                    raise ValueError(f"Leiaute posicional CAT mudou em {competencia}.")
                with flat_file.open("r", encoding="utf-8", newline="") as flat_stream:
                    flat_reader = csv.DictReader(flat_stream, delimiter=";", strict=True)
                    if flat_reader.fieldnames != flat_pointer["colunas"]:
                        raise ValueError(f"Esquema plano B mudou em {competencia}.")
                    raw_ordinal = 1
                    for flat_line in flat_reader:
                        raw_ordinal += 1
                        raw_line = next(raw_reader, None)
                        base_fact = next(fact_reader, None)
                        if raw_line is None or base_fact is None:
                            raise ValueError(f"Fim inesperado de origem/fato em {competencia}.")
                        if len(raw_line) != 27 or len(base_fact) != len(fact_cols):
                            raise ValueError(f"Largura inválida em {competencia}, ordinal {raw_ordinal}.")
                        if (flat_line["competencia_nominal"] != competencia
                                or flat_line["recurso_id"] != raw_resource["recurso"]
                                or int(flat_line["posicao_linha_origem"]) != raw_ordinal):
                            raise ValueError(f"Chave de origem/ordinal divergente em {competencia}, linha {raw_ordinal}.")
                        _validar_projecao_fonte(raw_line, flat_line, raw_resource["recurso"],
                                                competencia, raw_ordinal)
                        arquivo_origem = flat_resource["nome"]
                        esperado = _esperado_fato(flat_line, arquivo_origem, fact_cols, mapas, mapa_anatomia)
                        if base_fact != esperado:
                            raise ValueError(f"Atributo fato pré-existente diverge da origem em {competencia}, ordinal {raw_ordinal}.")

                        uf_original = raw_line[19]
                        uf_key, uf_oficial, uf_status = _classificar_uf(uf_original, estados_nome)
                        if uf_status == "Sem correspondência":
                            resumo_status["sem_correspondencia"] += 1
                            # O universo de desenvolvimento foi comprovado integralmente no domínio;
                            # uma nova categoria não é incorporada automaticamente ao candidato.
                            raise ValueError(f"Valor P20 fora do domínio oficial em {competencia}; candidato bloqueado.")
                        if uf_key not in estados_por_chave:
                            raise ValueError("Chave de UF não possui membro dimensional.")
                        resumo_status[uf_status] += 1
                        posicao = str(raw_ordinal)
                        source_key = f"{arquivo_origem}\x1f{posicao}"
                        hash_ordem.update(source_key.encode("utf-8") + b"\n")
                        fact_writer.writerow([*base_fact, posicao, uf_key])
                        audit_writer.writerow([arquivo_origem, raw_resource["recurso"], posicao, uf_original, uf_status])
                        rows_total += 1
                    if next(raw_reader, None) is not None:
                        raise ValueError(f"Há registros adicionais no bruto {competencia}.")
                if rows_total != sum(contagens_esperadas[mes] for mes in COMPETENCIAS_B[:COMPETENCIAS_B.index(competencia)+1]):
                    raise ValueError(f"Contagem cumulativa divergente após {competencia}.")
            if next(fact_reader, None) is not None:
                raise ValueError("A fato-base contém linhas sem correspondência no B bruto.")

        if rows_total != 624852 or sum(resumo_status.values()) != rows_total:
            raise ValueError("Total de linhas ou estados geográficos diverge da composição B.")
        if resumo_status["Correspondência oficial"] < MINIMO_CELULA or resumo_status["Ausente"] < MINIMO_CELULA:
            raise ValueError("A dimensão UF contém status raros; publicação candidata bloqueada.")

        dim_uf_path = tmpdir / f"{DIM_UF}.csv"
        with dim_uf_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUNAS_DIM_UF, delimiter=";", lineterminator="\r\n")
            writer.writeheader()
            for key in sorted(estados_por_chave):
                writer.writerow(estados_por_chave[key])

        tabelas = {}
        for nome in ("FatoCAT", DIM_UF, "AuditoriaGeografiaUF"):
            arquivo = tmpdir / f"{nome}.csv"
            linhas = _contar_registros_csv(arquivo)
            tabelas[nome] = {"arquivo": arquivo.name, "linhas": linhas, "bytes": arquivo.stat().st_size,
                             "sha256": _sha256_arquivo(arquivo)}
        candidato = {
            "contrato": CONTRATO,
            "estado": "candidato_local_nao_promovido",
            "identidade": identidade,
            "politica": "B-2026-v1",
            "registros": rows_total,
            "origem": {
                "manifesto_plano_sha256": flat_manifest_hash,
                "snapshot_plano": flat_pointer["diretorio_csv"],
                "snapshot_dimensional_base": base_v3.name,
                "manifesto_dimensional_base_sha256": base_manifest_sha,
                "manifesto_v2_sha256": base_manifest["origem"]["sha256_manifesto_v2"],
                "fato_base_sha256": base_manifest["tabelas"]["FatoCAT"]["sha256"],
                "manifesto_integral_sha256": _sha256_arquivo(quality_manifest_path),
                "referencias_uf": geometadados,
            },
            "correspondencia_individual": {
                "chave_origem_composta": ["arquivo_origem", "posicao_linha_origem"],
                "posicoes_origem_sequenciais_e_unicas": True,
                "transformacao_origem_reexecutada_linha_a_linha": True,
                "campos_publicacao_plana_reconciliados": list(CAMPOS_PROJECAO_B),
                "nascimento_usado_somente_em_memoria_para_faixa_etaria": True,
                "atributos_fato_originais_conferidos_linha_a_linha": fact_cols,
                "registros_conferidos": rows_total,
                "sha256_ordem_chaves_origem": hash_ordem.hexdigest(),
                "nao_define_identidade_de_acidente_ou_trabalhador": True,
            },
            "geografia": {
                "campo_fonte": "P20 UF Munic. Empregador",
                "semantica": "UF cadastral do município do empregador; não localização da ocorrência ou residência",
                "chave_fato": "uf_empregador_key",
                "campo_chave_fato_tecnico": "posicao_linha_origem",
                "status_contagens": dict(resumo_status),
                "dimensao_grupo": DIM_UF,
                "valores_originais_por_linha": "AuditoriaGeografiaUF.csv local, fora do modelo analítico e da exportação documental",
                "uf_ocorrencia": "P19 não lida nem integrada; permanece bloqueada",
                "municipio_empregador": "P13 não integrado neste candidato; a chave geográfica é apenas UF/região",
            },
            "dimensoes": {
                DIM_UF: {"grao": "código de UF oficial e membros de ausência/não correspondência",
                         "colunas": list(COLUNAS_DIM_UF), "membros_oficiais": len(estados),
                         "linhas": len(estados_por_chave)},
            },
            "tabelas": tabelas,
            "privacidade": {
                "campos_pessoais_decodificados_em_memoria": True,
                "data_nascimento_consultada_somente_para_recalcular_faixa_etaria": True,
                "demais_campos_pessoais_usados_nao": True,
                "campos_pessoais_persistidos": False,
                "microdados_cat_publicos": False,
                "somente_agregados_no_manifesto": True,
                "artefatos_locais_ignorados_pelo_git": True,
            },
            "gerado_em": date.today().isoformat(),
        }
        (tmpdir / "manifesto.json").write_text(json.dumps(candidato, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmpdir.rename(destino)
        return {**candidato, "diretorio": str(destino)}
    except Exception:
        shutil.rmtree(tmpdir, ignore_errors=True)
        raise


def validar_candidato(raiz: Path, base_v3: Path, candidato: Path) -> dict:
    """Reabre candidato e repete a prova ordinal/raw/fato em uma passagem independente."""
    raiz, base_v3, candidato = raiz.resolve(), base_v3.resolve(), candidato.resolve()
    temporarios = (raiz / "data/temporarios").resolve()
    if not candidato.is_relative_to(temporarios):
        raise ValueError("Candidato geográfico fora da área local ignorada.")
    manifesto_candidato = _ler_json(candidato / "manifesto.json")
    if (manifesto_candidato.get("contrato") != CONTRATO
            or manifesto_candidato.get("estado") != "candidato_local_nao_promovido"
            or manifesto_candidato.get("registros") != 624852):
        raise ValueError("Manifesto do candidato não corresponde ao contrato geográfico B.")
    for tabela, info in manifesto_candidato["tabelas"].items():
        arquivo = candidato / info["arquivo"]
        if (_sha256_arquivo(arquivo) != info["sha256"]
                or _contar_registros_csv(arquivo) != info["linhas"]):
            raise ValueError(f"Hash do candidato divergente: {tabela}.")
    base_manifest_path = base_v3 / "manifesto.json"
    base_manifest = _ler_json(base_manifest_path)
    if (_sha256_arquivo(base_manifest_path) != manifesto_candidato["origem"]["manifesto_dimensional_base_sha256"]
            or _sha256_arquivo(base_v3 / "FatoCAT.csv") != manifesto_candidato["origem"]["fato_base_sha256"]):
        raise ValueError("A base v3 mudou desde a geração do candidato.")
    flat_pointer_path = raiz / PONTEIRO_PLANO
    flat_pointer = _ler_json(flat_pointer_path)
    if _sha256_arquivo(flat_pointer_path) != manifesto_candidato["origem"]["manifesto_plano_sha256"]:
        raise ValueError("A publicação plana mudou desde a geração do candidato.")
    if flat_pointer.get("colunas") != list(CAMPOS_PROJECAO_B):
        raise ValueError("Campos da publicação plana não correspondem à projeção B validável.")
    quality_path = raiz / MANIFESTO_INTEGRAL
    quality = _ler_json(quality_path)
    if _sha256_arquivo(quality_path) != manifesto_candidato["origem"]["manifesto_integral_sha256"]:
        raise ValueError("O manifesto integral mudou desde a geração do candidato.")
    refs = _geometadados(raiz)
    if refs != manifesto_candidato["origem"]["referencias_uf"]:
        raise ValueError("As referências oficiais mudaram desde a geração do candidato.")

    estados, _ = _ler_uf_api(raiz / REFERENCIA_UF)
    estados_nome = {_normalizar(valor["nome_uf"]): valor for valor in estados.values()}
    dim_file = candidato / f"{DIM_UF}.csv"
    with dim_file.open("r", encoding="utf-8", newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=";", strict=True)
        if leitor.fieldnames != list(COLUNAS_DIM_UF):
            raise ValueError("Esquema de DimUFEmpregador divergente.")
        dim_rows = list(leitor)
    dim_by_key = {row["Chave"]: row for row in dim_rows}
    if len(dim_by_key) != len(dim_rows):
        raise ValueError("Chaves duplicadas em DimUFEmpregador.")
    if set(k for k in dim_by_key if k not in {AUSENTE, SEM_CORRESPONDENCIA}) != set(estados):
        raise ValueError("Domínio de UF no candidato diverge do IBGE.")
    for codigo, estado in estados.items():
        linha = dim_by_key[codigo]
        if (linha["CodigoIBGE_UF"], linha["SiglaUF"], linha["NomeUFOficial"], linha["RegiaoBrasileira"],
                linha["StatusCorrespondenciaUF"]) != (
            codigo, estado["sigla"], estado["nome_uf"], estado["regiao_brasileira"], "Correspondência oficial"
        ):
            raise ValueError(f"Atributos oficiais divergentes para a UF {codigo}.")
    if (dim_by_key.get(AUSENTE, {}).get("StatusCorrespondenciaUF") != "Ausente"
            or dim_by_key.get(SEM_CORRESPONDENCIA, {}).get("StatusCorrespondenciaUF") != "Sem correspondência"):
        raise ValueError("Estados especiais de ausência/domínio não estão identificados.")

    fact_cols = base_manifest["tabelas"]["FatoCAT"]["colunas"]
    mapas = {dimensao: _mapa_dimensao(base_v3, base_manifest, dimensao, campo_origem)
             for dimensao, campo_origem in MAPPINGS_FATO.values()}
    mapa_anatomia = _mapa_anatomia(base_v3, base_manifest)
    raw_by_comp = {r["competencia"]: r for r in quality["recursos"] if r.get("status") == "processado"}
    flat_by_comp = {r["competencia_nominal"]: r for r in flat_pointer["recursos"]}
    flat_files = {x["nome"].removeprefix("CAT-").removesuffix(".csv"): x for x in flat_pointer["arquivos"]}
    status_count = Counter()
    total = 0
    candidato_fact_path = candidato / "FatoCAT.csv"
    audit_path = candidato / "AuditoriaGeografiaUF.csv"
    with (base_v3 / "FatoCAT.csv").open("r", encoding="utf-8", newline="") as base_stream, \
         candidato_fact_path.open("r", encoding="utf-8", newline="") as fact_stream, \
         audit_path.open("r", encoding="utf-8", newline="") as audit_stream:
        base_reader, fact_reader = csv.reader(base_stream, delimiter=";", strict=True), csv.reader(fact_stream, delimiter=";", strict=True)
        audit_reader = csv.DictReader(audit_stream, delimiter=";", strict=True)
        if next(base_reader, None) != fact_cols:
            raise ValueError("Cabeçalho da fato-base alterado.")
        if next(fact_reader, None) != [*fact_cols, *COLUNAS_FATO_NOVAS]:
            raise ValueError("Cabeçalho da fato candidata divergente.")
        if audit_reader.fieldnames != list(COLUNAS_AUDITORIA):
            raise ValueError("Cabeçalho da auditoria P20 divergente.")
        for competencia in COMPETENCIAS_B:
            raw_resource = raw_by_comp[competencia]
            flat_file_info = flat_files[competencia]
            nome_arquivo = flat_file_info["nome"]
            arquivo_plano = raiz / "data/analitica/cat" / flat_pointer["diretorio_csv"] / nome_arquivo
            if _sha256_arquivo(arquivo_plano) != flat_file_info["sha256"]:
                raise ValueError(f"Hash plano divergente em validação independente: {competencia}.")
            zip_path = raiz / "data" / raw_resource["arquivo_bruto"]
            if _sha256_arquivo(zip_path) != raw_resource["sha256"]:
                raise ValueError(f"Hash bruto divergente em validação independente: {competencia}.")
            with zipfile.ZipFile(zip_path) as zip_in:
                csv_name = [name for name in zip_in.namelist() if name.lower().endswith(".csv")]
                if len(csv_name) != 1:
                    raise ValueError(f"Membro CSV ambíguo em {competencia}.")
                raw_text, _ = _decodificar_csv(zip_in.read(csv_name[0]))
            raw_reader = csv.reader(io.StringIO(raw_text, newline=""), delimiter=";", strict=True)
            raw_header = next(raw_reader, None)
            if raw_header is None or len(raw_header) != 27 or raw_header[19] != "UF Munic. Empregador":
                raise ValueError(f"Campo P20 ou layout inesperado em {competencia}.")
            with arquivo_plano.open("r", encoding="utf-8", newline="") as plano_stream:
                plano_reader = csv.DictReader(plano_stream, delimiter=";", strict=True)
                ordinal = 1
                for plano_row in plano_reader:
                    ordinal += 1
                    raw_row = next(raw_reader, None)
                    base_row = next(base_reader, None)
                    fato_row = next(fact_reader, None)
                    auditoria_row = next(audit_reader, None)
                    if any(registro is None for registro in (raw_row, base_row, fato_row, auditoria_row)):
                        raise ValueError(f"Fim prematuro em validação {competencia}/{ordinal}.")
                    if (len(raw_row) != 27 or int(plano_row["posicao_linha_origem"]) != ordinal
                            or plano_row["recurso_id"] != raw_resource["recurso"]
                            or plano_row["competencia_nominal"] != competencia):
                        raise ValueError(f"Chave ordinal/plana divergente em validação {competencia}/{ordinal}.")
                    _validar_projecao_fonte(raw_row, plano_row, raw_resource["recurso"], competencia, ordinal)
                    base_esperada = _esperado_fato(plano_row, nome_arquivo, fact_cols, mapas, mapa_anatomia)
                    if base_row != base_esperada or fato_row[:len(fact_cols)] != base_row:
                        raise ValueError(f"Atributos fato pré-existentes divergiram em validação {competencia}/{ordinal}.")
                    if (fato_row[len(fact_cols)] != str(ordinal)
                            or fato_row[len(fact_cols)] != auditoria_row["posicao_linha_origem"]
                            or fato_row[3] != nome_arquivo
                            or auditoria_row["arquivo_origem"] != nome_arquivo
                            or auditoria_row["recurso_id"] != raw_resource["recurso"]):
                        raise ValueError(f"Identidade técnica composta divergente em {competencia}/{ordinal}.")
                    uf_original = raw_row[19]
                    uf_key, uf_info, status = _classificar_uf(uf_original, estados_nome)
                    if (fato_row[len(fact_cols) + 1] != uf_key
                            or auditoria_row["uf_empregador_original"] != uf_original
                            or auditoria_row["StatusCorrespondenciaUF"] != status
                            or dim_by_key[uf_key]["StatusCorrespondenciaUF"] != status):
                        raise ValueError(f"P20/original/status/chave não reconciliam em {competencia}/{ordinal}.")
                    status_count[status] += 1
                    total += 1
                if next(raw_reader, None) is not None:
                    raise ValueError(f"Registros excedentes no bruto em {competencia}.")
        if any(next(reader, None) is not None for reader in (base_reader, fact_reader, audit_reader)):
            raise ValueError("Uma das tabelas contém linhas sem correspondência ao B.")
    if total != 624852 or dict(status_count) != manifesto_candidato["geografia"]["status_contagens"]:
        raise ValueError("Contagem final do candidato diverge da revalidação.")
    if status_count["Correspondência oficial"] < MINIMO_CELULA or status_count["Ausente"] < MINIMO_CELULA:
        raise ValueError("O candidato contém status UF com célula abaixo do limiar.")
    return {"validado": True, "registros": total, "status": dict(status_count),
            "campos_bruto_plano_reconciliados_linha_a_linha": list(CAMPOS_PROJECAO_B),
            "atributos_fato_anteriores_preservados_linha_a_linha": True,
            "chave_origem_composta_unica_por_ordem_validada": True,
            "dimensao_uf_reconciliada_com_ibge": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--base-v3", type=Path, required=True,
                        help="snapshot v3 isolado e inativo que serve de base para validação linha a linha")
    parser.add_argument("--saida", type=Path,
                        help="diretório candidato novo dentro de data/temporarios; se omitido, usa identidade determinística")
    parser.add_argument("--validar", type=Path,
                        help="reabre e reconcilia independentemente um candidato já gerado; não o altera")
    args = parser.parse_args()
    if args.validar:
        resultado = validar_candidato(args.raiz, args.base_v3, args.validar)
    else:
        resultado = materializar(args.raiz, args.base_v3, args.saida)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
