"""Normaliza o leiaute público de 27 colunas da CAT aprovado para o piloto."""

from __future__ import annotations

import csv
from collections import Counter
from datetime import date, datetime
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
import zipfile


CONTRATO = "cat-piloto-27-colunas-v1"
VERSAO_REGRAS = "2026-11-29.2"
LAYOUT = (
    "Agente  Causador  Acidente", "Data Acidente", "CBO", "CBO", "CID-10", "CID-10",
    "CNAE2.0 Empregador", "CNAE2.0 Empregador", "Emitente CAT", "Espécie do benefício",
    "Filiação Segurado", "Indica Óbito Acidente", "Munic Empr", "Natureza da Lesão",
    "Origem de Cadastramento CAT", "Parte Corpo Atingida", "Sexo", "Tipo do Acidente",
    "UF  Munic.  Acidente", "UF Munic. Empregador", "Data  Afastamento",
    "Data Despacho Benefício", "Data Acidente", "Data Nascimento", "Data Emissão CAT",
    "Tipo de Empregador", "CNPJ/CEI Empregador",
)
_SOURCE_FIELDS = (
    "agente_causador_original", "data_acidente_competencia_origem", "data_acidente_competencia_origem_original",
    "cbo_codigo", "cbo_descricao",
    "cid10_codigo_bloqueado", "cid10_descricao_bloqueada", "cnae_codigo", "cnae_codigo_original", "cnae_descricao",
    "emitente_cat", "especie_beneficio", "filiacao_segurado", "indicador_obito_acidente",
    "municipio_empregador_original", "natureza_lesao_original", "origem_cadastramento_cat",
    "parte_corpo_original", "codigo_parte_corpo_original", "sexo_original", "tipo_acidente_original",
    "uf_ocorrencia_original_bloqueada", "uf_empregador_sede", "data_afastamento",
    "data_afastamento_original", "data_despacho_beneficio", "data_despacho_beneficio_original",
    "data_acidente", "data_acidente_original", "data_emissao_cat", "data_emissao_cat_original",
    "tipo_empregador",
)
CAMPOS_SAIDA = (
    "chave_linha_tecnica", "recurso_id", "arquivo_sha256", "posicao_linha_origem",
    "competencia_nominal", "coleta_utc", *_SOURCE_FIELDS,
    "faixa_etaria_na_ocorrencia", "grupo_anatomico", "subregiao_anatomica",
    "status_mapeamento_anatomico", "versao_mapeamento_anatomico", "status_data_ocorrencia",
    "status_data_emissao", "status_uf_ocorrencia", "status_cid10", "status_lateralidade",
    "regiao_visualizavel",
)

_AUSENTES = {"", "-", "{n class}", "{ñ class}", "em branco"}
_DATA_AUSENTE = _AUSENTES | {"0000/00", "000000", "00/00/0000", "0000-00-00"}
_UFS = frozenset((
    "Acre", "Alagoas", "Amapá", "Amazonas", "Bahia", "Ceará", "Distrito Federal",
    "Espírito Santo", "Goiás", "Maranhão", "Mato Grosso", "Mato Grosso do Sul", "Minas Gerais",
    "Pará", "Paraíba", "Paraná", "Pernambuco", "Piauí", "Rio de Janeiro", "Rio Grande do Norte",
    "Rio Grande do Sul", "Rondônia", "Roraima", "Santa Catarina", "São Paulo", "Sergipe", "Tocantins",
))
_TIPOS_ACIDENTE = {"tipico": "Típico", "trajeto": "Trajeto", "doenca": "Doença"}
_DOMINIOS = {
    "indicador_obito_acidente": {"sim", "nao"},
    "tipo_empregador": {"cnpj/cgc", "cpf", "nit", "ignorado"},
}
_GRUPOS_VISUAIS = frozenset({
    "Cabeca", "Bracos", "Pescoco", "Maos", "Ombros", "Tronco", "Dorso", "Quadris",
    "Pernas", "Joelhos", "Pes",
})
_MAPA_ANATOMICO = {
    "cranio inclusive en": ("Cabeca", "Crânio", "correspondencia_inequivoca"),
    "cranio inclusive": ("Cabeca", "", "regiao_ampla"),
    "ouvido externo med": ("Cabeca", "Ouvido", "correspondencia_inequivoca"),
    "olho inclusive nerv": ("Cabeca", "Olho", "correspondencia_inequivoca"),
    "nariz inclusive fos": ("Cabeca", "Nariz", "correspondencia_inequivoca"),
    "boca inclusive labi": ("Cabeca", "Boca", "correspondencia_inequivoca"),
    "mandibula inclusive": ("Cabeca", "Mandíbula", "correspondencia_inequivoca"),
    "face partes multipl": ("Cabeca", "", "regiao_ampla"),
    "cabeca partes multi": ("Cabeca", "", "regiao_ampla"),
    "cabeca nic": ("Cabeca", "", "regiao_ampla"),
    "braco entre o punho": ("Bracos", "Braço", "correspondencia_inequivoca"),
    "braco acima do coto": ("Bracos", "Braço", "regiao_ampla"),
    "pescoco": ("Pescoco", "Pescoço", "correspondencia_inequivoca"),
    "cotovelo": ("Bracos", "Cotovelo", "correspondencia_inequivoca"),
    "antebraco entre o p": ("Bracos", "Antebraço", "correspondencia_inequivoca"),
    "punho": ("Bracos", "Punho", "correspondencia_inequivoca"),
    "mao exceto punho ou": ("Maos", "Mão", "correspondencia_inequivoca"),
    "dedo": ("Maos", "Dedos da mão", "correspondencia_inequivoca"),
    "membros superiores": ("Superiores", "", "regiao_ampla"),
    "ombro": ("Ombros", "Ombro", "correspondencia_inequivoca"),
    "torax inclusive org": ("Tronco", "Tórax", "correspondencia_inequivoca"),
    "dorso inclusive mus": ("Dorso", "Dorso", "correspondencia_inequivoca"),
    "abdome inclusive or": ("Tronco", "Abdome", "correspondencia_inequivoca"),
    "quadris inclusive p": ("Quadris", "Quadris", "correspondencia_inequivoca"),
    "tronco parte multip": ("TroncoGeral", "", "regiao_ampla"),
    "tronco nic": ("TroncoGeral", "", "regiao_ampla"),
    "perna entre o torno": ("Pernas", "Perna", "correspondencia_inequivoca"),
    "coxa": ("Pernas", "Coxa", "correspondencia_inequivoca"),
    "joelho": ("Joelhos", "Joelho", "correspondencia_inequivoca"),
    "perna do tornozelo": ("Pernas", "Perna", "correspondencia_inequivoca"),
    "articulacao do torno": ("Pes", "Tornozelo", "correspondencia_inequivoca"),
    "pe exceto artelhos": ("Pes", "Pé", "correspondencia_inequivoca"),
    "artelho": ("Pes", "Artelhos", "correspondencia_inequivoca"),
    "membros inferiores": ("Inferiores", "", "regiao_ampla"),
    "partes multiplas": ("Multiplas", "", "partes_multiplas"),
    "partes multiplas a": ("Multiplas", "", "partes_multiplas"),
    "sistemas e aparelhos": ("Sistemas", "", "sistema_aparelho"),
    "aparelho circulatori": ("Sistemas", "Circulatório", "correspondencia_inequivoca"),
    "aparelho respiratori": ("Sistemas", "Respiratório", "correspondencia_inequivoca"),
    "sistema nervoso": ("Sistemas", "Nervoso", "correspondencia_inequivoca"),
    "aparelho digestivo": ("Sistemas", "Digestivo", "correspondencia_inequivoca"),
    "aparelho genito urin": ("Sistemas", "Gênito-urinário", "correspondencia_inequivoca"),
    "sistema musculo esqu": ("Sistemas", "Musculoesquelético", "sistema_aparelho"),
    "localizacao da lesao": ("SemLocal", "", "lesao_sem_localizacao"),
}
_MAPA_AUSENTE = {"partes multiplas": ("Multiplas", "partes_multiplas")}


class ErroTransformacao(ValueError):
    """Erro de estrutura sem exposição dos valores da fonte."""


def _fold(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", valor.casefold())
    return "".join(c for c in texto if not unicodedata.combining(c))


_UF_FOLDED = frozenset(_fold(value) for value in _UFS)
_MISSING_FOLDED = frozenset(_fold(item) for item in _AUSENTES)
_DATE_MISSING_FOLDED = frozenset(_fold(item) for item in _DATA_AUSENTE)


def _clean(valor: str) -> str:
    valor = " ".join(valor.split())
    if _fold(valor) in _MISSING_FOLDED:
        return ""
    return valor


def _data(valor: str, contadores: Counter) -> tuple[str, str]:
    limpo = " ".join(valor.strip().split())
    if _fold(limpo) in _DATE_MISSING_FOLDED:
        contadores["ausente"] += 1
        return "", "ausente"
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(limpo, formato).date().isoformat(), "valida"
        except ValueError:
            pass
    for formato in ("%Y/%m", "%Y-%m", "%Y%m"):
        try:
            parsed = datetime.strptime(limpo, formato).date()
            return parsed.strftime("%Y-%m"), "valida_mes"
        except ValueError:
            pass
    contadores["invalida"] += 1
    return "", "invalida"


def _age_band(nascimento: str, ocorrencia: str, quality: Counter) -> str:
    if not nascimento or not ocorrencia or len(nascimento) != 10 or len(ocorrencia) != 10:
        quality["idade_sem_datas_diarias_validas"] += 1
        return ""
    birth = date.fromisoformat(nascimento)
    event = date.fromisoformat(ocorrencia)
    age = event.year - birth.year - ((event.month, event.day) < (birth.month, birth.day))
    if age < 0 or age > 110:
        quality["idade_fora_de_0_a_110"] += 1
        return ""
    if age < 18:
        return "0–17"
    if age < 30:
        return "18–29"
    if age < 40:
        return "30–39"
    if age < 50:
        return "40–49"
    if age < 60:
        return "50–59"
    return "60+"


def _anatomia(valor: str) -> tuple[str, str, str]:
    chave = re.sub(r"[^a-z0-9]+", " ", _fold(" ".join(valor.split()))).strip()
    if not chave:
        return "", "", "ausente"
    if chave in _MAPA_ANATOMICO:
        return _MAPA_ANATOMICO[chave]
    for rotulo, (grupo, status) in _MAPA_AUSENTE.items():
        if chave == rotulo:
            return grupo, "", status
    return "", "", "sem_correspondencia"


def _domain_status(value: str, domain: set[str] | frozenset[str]) -> str:
    if not value or _fold(value) in _MISSING_FOLDED:
        return "ausente"
    return "conhecido" if _fold(value) in domain else "fora_do_dominio_observado"


def _quality_code(value: str, pattern: str) -> str:
    if not value or _fold(value) in _MISSING_FOLDED:
        return "ausente"
    if re.fullmatch(pattern, value):
        return "formato_observado"
    return "fora_do_formato_observado"


def _original(value: str) -> str:
    """Mantém inclusive datas não interpretáveis e marcadores publicados."""
    return " ".join(value.split())


def _csv_bytes(path: Path) -> tuple[bytes, str]:
    if path.suffix.lower() == ".zip":
        try:
            with zipfile.ZipFile(path) as archive:
                members = [item for item in archive.infolist() if item.filename.lower().endswith(".csv")]
                if len(members) != 1:
                    raise ErroTransformacao("O ZIP precisa conter exatamente um CSV.")
                return archive.read(members[0]), members[0].filename
        except (zipfile.BadZipFile, RuntimeError) as error:
            raise ErroTransformacao("Arquivo ZIP inválido ou incompleto.") from error
    return path.read_bytes(), path.name


def _read_source(path: Path):
    payload, member = _csv_bytes(path)
    if payload.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    else:
        try:
            payload.decode("utf-8")
            encoding = "utf-8"
        except UnicodeDecodeError:
            encoding = "cp1252"
    try:
        reader = csv.reader(io.StringIO(payload.decode(encoding), newline=""), delimiter=";", strict=True)
        header = next(reader)
    except (StopIteration, UnicodeDecodeError, csv.Error) as error:
        raise ErroTransformacao("Não foi possível ler cabeçalho/codificação do CSV.") from error
    if tuple(header) != LAYOUT:
        raise ErroTransformacao("Leiaute incompatível com o contrato piloto de 27 colunas.")
    return reader, encoding, member


def fingerprint_linha(valores):
    return hashlib.sha256(json.dumps(valores, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def processar(origem: dict, destino: Path) -> tuple[dict, Counter]:
    """Processa um ZIP ou CSV oficial, sem gravar CPF/CNPJ ou nascimento no CSV tratado."""
    source_path = Path(origem["caminho"])
    reader, encoding, member = _read_source(source_path)
    qualidade = {
        "contrato": CONTRATO, "versao_regras": VERSAO_REGRAS, "sha256_arquivo": origem["sha256"],
        "membro_csv": member, "codificacao_origem": encoding, "delimitador": ";",
        "lidos": 0, "processados": 0, "nao_processados": 0, "cabecalhos_repetidos": 0,
        "datas": {"data_acidente": Counter(), "data_acidente_competencia": Counter(),
                  "data_emissao": Counter(), "data_afastamento": Counter(), "data_despacho": Counter(),
                  "data_nascimento": Counter(), "distribuicao_ocorrencia_por_mes": Counter(),
                  "distribuicao_emissao_por_mes": Counter()},
        "avisos": Counter(), "campos_analiticos_ausentes": Counter(),
        "anatomia": Counter(), "idade": Counter(), "tipos_acidente": Counter(),
        "dominios": Counter(), "codigos": Counter(), "emissao_posterior_a_ocorrencia": 0,
        "ocorrencias_fora_da_competencia_nominal": 0, "divergencias_data_acidente_p2_p23": 0,
        "anatomia_visualizavel": 0,
        "linhas_identicas_excedentes": 0,
    }
    fingerprints = Counter()
    date_indexes = {1: "data_acidente_competencia", 20: "data_afastamento", 21: "data_despacho",
                    22: "data_acidente", 23: "data_nascimento", 24: "data_emissao"}
    destination = Path(destino)
    if not destination.parent.is_dir():
        raise ErroTransformacao("A pasta temporária de saída não existe.")
    try:
        with destination.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=CAMPOS_SAIDA, delimiter=";", lineterminator="\n")
            writer.writeheader()
            for position, row in enumerate(reader, start=2):
                if not row:
                    continue
                if tuple(row) == LAYOUT:
                    qualidade["cabecalhos_repetidos"] += 1
                    continue
                if len(row) != len(LAYOUT):
                    qualidade["nao_processados"] += 1
                    raise ErroTransformacao(
                        f"Registro lógico {position - 1}: esperadas {len(LAYOUT)} colunas, recebidas {len(row)}. "
                        f"Lidas até aqui {qualidade['lidos']}; linhas não processadas {qualidade['nao_processados']}. "
                        "Conteúdo da linha omitido."
                    )
                qualidade["lidos"] += 1
                fingerprints[fingerprint_linha(row).hexdigest()] += 1
                dates = {}
                for index, label in date_indexes.items():
                    parsed, status = _data(row[index], qualidade["datas"][label])
                    dates[index] = (parsed, status)
                if dates[22][0]:
                    qualidade["datas"]["distribuicao_ocorrencia_por_mes"][dates[22][0][:7]] += 1
                if dates[24][0]:
                    qualidade["datas"]["distribuicao_emissao_por_mes"][dates[24][0][:7]] += 1
                values = [_clean(value) for value in row]
                cnae_code_original = _original(row[6])
                if values[6] == "0000":
                    values[6] = ""
                    qualidade["campos_analiticos_ausentes"]["cnae_codigo_marcador_0000"] += 1
                anatomy = _anatomia(values[15])
                quality_type = _fold(values[17])
                if quality_type not in _TIPOS_ACIDENTE:
                    qualidade["tipos_acidente"]["desconhecido_ou_ausente"] += 1
                else:
                    qualidade["tipos_acidente"][_TIPOS_ACIDENTE[quality_type]] += 1
                qualidade["anatomia"][anatomy[2]] += 1
                visible = anatomy[0] in _GRUPOS_VISUAIS
                qualidade["anatomia_visualizavel"] += visible
                normalized_date = dates[22][0]
                issue_date = dates[24][0]
                domain_status = {
                    "tipo_acidente": "conhecido" if quality_type in _TIPOS_ACIDENTE else _domain_status(values[17], set(_TIPOS_ACIDENTE)),
                    "obito": _domain_status(values[11], _DOMINIOS["indicador_obito_acidente"]),
                    "uf_empregador": _domain_status("" if _fold(values[19]) == "zerado" else values[19], _UF_FOLDED),
                    "cbo_codigo": _quality_code(values[2], r"\d{6}"),
                    "cnae_codigo": _quality_code(values[6], r"\d{4}"),
                    "tipo_empregador": _domain_status(values[25], _DOMINIOS["tipo_empregador"]),
                }
                for name, status in domain_status.items():
                    qualidade["dominios"][f"{name}:{status}"] += 1
                for name, status in (("cbo", domain_status["cbo_codigo"]), ("cnae", domain_status["cnae_codigo"])):
                    qualidade["codigos"][f"{name}:{status}"] += 1
                if normalized_date:
                    if normalized_date[:7] != origem["competencia"]:
                        qualidade["ocorrencias_fora_da_competencia_nominal"] += 1
                    if dates[1][0]:
                        if len(dates[1][0]) == 10 and len(normalized_date) == 10:
                            date_fields_diverge = dates[1][0] != normalized_date
                        else:
                            date_fields_diverge = dates[1][0][:7] != normalized_date[:7]
                        if date_fields_diverge:
                            qualidade["divergencias_data_acidente_p2_p23"] += 1
                if normalized_date and issue_date and len(normalized_date) == len(issue_date) == 10:
                    if issue_date > normalized_date:
                        qualidade["emissao_posterior_a_ocorrencia"] += 1
                output_row = {
                    "chave_linha_tecnica": f"{origem['sha256']}:{position}",
                    "recurso_id": origem["recurso"], "arquivo_sha256": origem["sha256"],
                    "posicao_linha_origem": position, "competencia_nominal": origem["competencia"],
                    "coleta_utc": origem["coleta_utc"],
                    "agente_causador_original": values[0],
                    "data_acidente_competencia_origem": dates[1][0],
                    "data_acidente_competencia_origem_original": _original(row[1]),
                    "cbo_codigo": values[2], "cbo_descricao": values[3],
                    "cid10_codigo_bloqueado": values[4], "cid10_descricao_bloqueada": values[5],
                    "cnae_codigo": values[6], "cnae_codigo_original": cnae_code_original,
                    "cnae_descricao": values[7],
                    "emitente_cat": values[8], "especie_beneficio": values[9],
                    "filiacao_segurado": values[10], "indicador_obito_acidente": values[11],
                    "municipio_empregador_original": values[12], "natureza_lesao_original": values[13],
                    "origem_cadastramento_cat": values[14], "parte_corpo_original": values[15],
                    "sexo_original": values[16], "tipo_acidente_original": values[17],
                    "uf_ocorrencia_original_bloqueada": _original(row[18]), "uf_empregador_sede": values[19],
                    "data_afastamento": dates[20][0], "data_afastamento_original": _original(row[20]),
                    "data_despacho_beneficio": dates[21][0], "data_despacho_beneficio_original": _original(row[21]),
                    "data_acidente": normalized_date, "data_acidente_original": _original(row[22]),
                    "data_emissao_cat": issue_date, "data_emissao_cat_original": _original(row[24]),
                    "tipo_empregador": values[25],
                    "faixa_etaria_na_ocorrencia": _age_band(dates[23][0], normalized_date, qualidade["idade"]),
                    "grupo_anatomico": anatomy[0], "subregiao_anatomica": anatomy[1],
                    "status_mapeamento_anatomico": anatomy[2],
                    "versao_mapeamento_anatomico": VERSAO_REGRAS,
                    "status_data_ocorrencia": dates[22][1], "status_data_emissao": dates[24][1],
                    "status_uf_ocorrencia": "bloqueada_para_analise",
                    "status_cid10": "bloqueado_para_analise",
                    "status_lateralidade": "indisponivel_na_fonte", "codigo_parte_corpo_original": "",
                    "regiao_visualizavel": "sim" if visible else "nao",
                }
                writer.writerow(output_row)
                qualidade["processados"] += 1
                for label, index in (("agente_causador", 0), ("cbo_codigo", 2), ("cbo_descricao", 3),
                                     ("cnae_codigo", 6), ("cnae_descricao", 7),
                                     ("natureza_lesao", 13), ("parte_corpo", 15)):
                    if not values[index]:
                        qualidade["campos_analiticos_ausentes"][label] += 1
                for label, index in (("uf_ocorrencia", 18), ("cid10", 4)):
                    if _fold(values[index]) in _MISSING_FOLDED:
                        qualidade["campos_analiticos_ausentes"][label] += 1
                sexo = _fold(values[16])
                if sexo == "indeterminado":
                    qualidade["campos_analiticos_ausentes"]["sexo_indeterminado"] += 1
                elif not sexo or sexo == "nao informado":
                    qualidade["campos_analiticos_ausentes"]["sexo_nao_informado"] += 1
                if normalized_date and issue_date and len(normalized_date) == len(issue_date) == 10:
                    if issue_date < normalized_date:
                        qualidade["avisos"]["emissao_anterior_a_ocorrencia"] += 1
                    if issue_date[:7] != origem["competencia"]:
                        qualidade["avisos"]["emissao_fora_da_competencia_nominal"] += 1
    except (csv.Error, UnicodeDecodeError, OSError) as error:
        raise ErroTransformacao("Falha de leitura ou escrita durante o tratamento.") from error
    qualidade["linhas_identicas_excedentes"] = sum(count - 1 for count in fingerprints.values())
    qualidade["nao_processados"] = max(qualidade["nao_processados"], qualidade["lidos"] - qualidade["processados"])
    qualidade["datas"] = {name: dict(counts) for name, counts in qualidade["datas"].items()}
    qualidade["avisos"] = dict(qualidade["avisos"])
    qualidade["campos_analiticos_ausentes"] = dict(qualidade["campos_analiticos_ausentes"])
    qualidade["anatomia"] = dict(qualidade["anatomia"])
    qualidade["idade"] = dict(qualidade["idade"])
    qualidade["tipos_acidente"] = dict(qualidade["tipos_acidente"])
    qualidade["dominios"] = dict(qualidade["dominios"])
    qualidade["codigos"] = dict(qualidade["codigos"])
    return qualidade, fingerprints
