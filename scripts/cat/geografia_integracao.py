"""Diagnostica, sem mutar dados publicados, geografia cadastral da composição B.

Usa somente biblioteca padrão. Os microdados são lidos em memória, por competência,
e apenas agregados são devolvidos. A referência oficial DTV é mantida em data/referencias-oficiais.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date
import hashlib
import io
import json
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


POLITICA_B = "B-2026-v1"
COMPETENCIAS_B = ("2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-08", "2026-09")
DTB_URL = "https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2025/DTB_2025.zip"
DTB_SHA256_OBSERVADO = "d077a0e48c36cf18bcc96268b4a436200c014c6b8522c1a62d894acaf39dad27"
API_UF_URL = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"
MINIMO_CELULA = 20

_NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
}
_UF_CODE_RE = re.compile(r"\A(\d{2})\Z")
_MUNICIPIO_RE = re.compile(r"\A\s*(\d{6})(?:\s*[-–—]\s*(.*))?\s*\Z")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _normalizar(texto: str) -> str:
    dobrado = unicodedata.normalize("NFKD", texto.casefold())
    sem_acentos = "".join(char for char in dobrado if not unicodedata.combining(char))
    return " ".join(sem_acentos.split())


def _ler_dtb_ods(caminho: Path) -> tuple[dict[str, dict], dict[str, dict], dict]:
    """Lê a planilha municipal da DTV 2025 sem dependência externa."""
    sha = hashlib.sha256(caminho.read_bytes()).hexdigest()
    with zipfile.ZipFile(caminho) as arquivo:
        nomes = [nome for nome in arquivo.namelist() if nome.rsplit("/", 1)[-1].upper() == "CONTENT.XML"]
        if len(nomes) != 1:
            raise ValueError("ODS inválido: content.xml ausente ou ambíguo.")
        raiz = ET.fromstring(arquivo.read(nomes[0]))

    municipios: dict[str, dict] = {}
    ufs: dict[str, dict] = {}
    data_base = ""
    planilhas = raiz.findall(".//table:table", _NS)
    if len(planilhas) != 1:
        raise ValueError("DTV ODS esperado deve conter uma planilha.")
    for indice, linha in enumerate(planilhas[0].findall("table:table-row", _NS)):
        valores: list[str] = []
        for celula in linha.findall("table:table-cell", _NS):
            repeticoes = int(celula.attrib.get("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}number-columns-repeated", "1"))
            valor = celula.attrib.get("{urn:oasis:names:tc:opendocument:xmlns:office:1.0}value")
            if valor is None:
                valor = "".join(texto.text or "" for texto in celula.findall(".//text:p", _NS))
            valores.extend([valor] * repeticoes)
        if indice == 3 and valores:
            data_base = valores[0].partition(":")[2].strip()
        if indice < 5 or not any(valores):
            continue
        valores += [""] * max(0, 9 - len(valores))
        codigo_uf, nome_uf, cod_rg_int, nome_rg_int, cod_rg_imm, nome_rg_imm, _, codigo_municipio, nome_municipio = valores[:9]
        if not re.fullmatch(r"\d{7}", codigo_municipio):
            continue
        prefixo = codigo_municipio[:6]
        registro = {
            "codigo_ibge": codigo_municipio,
            "prefixo_seis": prefixo,
            "codigo_uf": codigo_uf.zfill(2),
            "nome_uf": nome_uf,
            "nome_normalizado": _normalizar(nome_municipio),
            "nome": nome_municipio,
            "regiao_intermediaria_codigo": cod_rg_int.zfill(4),
            "regiao_intermediaria": nome_rg_int,
            "regiao_imediata_codigo": cod_rg_imm.zfill(6),
            "regiao_imediata": nome_rg_imm,
        }
        municipios.setdefault(prefixo, {"registros": []})["registros"].append(registro)
        ufs[registro["codigo_uf"]] = {"codigo_uf": registro["codigo_uf"], "nome_uf": nome_uf}
    duplicados = {prefixo: bloco["registros"] for prefixo, bloco in municipios.items() if len(bloco["registros"]) != 1}
    if not municipios or duplicados:
        raise ValueError(f"DTB prefixos municipais não são unívocos ({len(duplicados)} colisões).")
    return {k: v["registros"][0] for k, v in municipios.items()}, ufs, {
        "url": "https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/23701-divisao-territorialbrasileira",
        "arquivo": caminho.name,
        "sha256_ods": sha,
        "data_base": data_base,
        "municipios": len(municipios),
        "prefixos_unicos": len(municipios),
    }


def _ler_uf_api(caminho: Path) -> tuple[dict[str, dict], dict]:
    bruto = caminho.read_bytes()
    valores = json.loads(bruto.decode("utf-8"))
    estados = {}
    for item in valores:
        codigo = str(item["id"]).zfill(2)
        uf = item.get("regiao", {}).get("nome")
        estados[codigo] = {
            "codigo_uf": codigo,
            "sigla": item["sigla"],
            "nome_uf": item["nome"],
            "regiao_brasileira": uf,
        }
    if len(estados) != 27:
        raise ValueError(f"API IBGE de UFs retornou {len(estados)} itens, esperados 27.")
    return estados, {"url": API_UF_URL, "arquivo": caminho.name, "sha256_json": _sha256_bytes(bruto), "unidades_federacao": len(estados)}


def _decodificar_csv(dados: bytes) -> tuple[str, str]:
    for codificacao in ("utf-8-sig", "cp1252"):
        try:
            return dados.decode(codificacao), codificacao
        except UnicodeDecodeError:
            pass
    raise ValueError("CSV da CAT sem codificação UTF-8 ou Windows-1252 válida.")


def _origens_b(raiz: Path, manifesto: dict, cenario: dict) -> list[dict]:
    if manifesto.get("assinatura", {}).get("contrato") != "cat-piloto-27-colunas-v1":
        raise ValueError("Contrato CAT diferente do layout posicional previsto.")
    selecionadas = []
    recursos = {x["competencia"]: x for x in manifesto["recursos"] if x.get("status") == "processado"}
    esperados = cenario.get("registros_por_recurso_nominal", {})
    if set(esperados) != set(COMPETENCIAS_B):
        raise ValueError("A lista de recursos de B não corresponde a B-2026-v1.")
    for competencia in COMPETENCIAS_B:
        recurso = recursos.get(competencia)
        if recurso is None or recurso.get("processados") != esperados[competencia]:
            raise ValueError(f"Recurso B ausente ou com contagem divergente: {competencia}.")
        caminho = raiz / "data" / recurso["arquivo_bruto"]
        if not caminho.is_file() or _sha256_bytes(caminho.read_bytes()) != recurso["sha256"]:
            raise ValueError(f"Bruto CAT ausente ou hash divergente: {competencia}.")
        selecionadas.append({**recurso, "caminho_local": caminho})
    return selecionadas


def _parse_codigo_municipio(valor: str, sigla_uf: str | None = None) -> tuple[str | None, str | None]:
    correspondencia = _MUNICIPIO_RE.fullmatch(valor or "")
    if not correspondencia:
        return None, None
    codigo = correspondencia.group(1)
    nome = correspondencia.group(2) or None
    if codigo == "000000":
        return None, None
    # Remoção determinística do sufixo de UF, somente quando coincide com a
    # sigla oficial associada ao prefixo do código municipal candidato.
    if nome and sigla_uf:
        sufixo = re.search(r"-([A-Za-z]{2})\s*\Z", nome)
        if sufixo and sufixo.group(1).upper() == sigla_uf.upper():
            nome = nome[:sufixo.start()].rstrip()
    return codigo, nome


def _percentual_codigo_municipal_publicavel(
    uf_validada: int, municipio_validado: int, registros: int
) -> float | None:
    """Publica cobertura municipal apenas quando as duas células da partição têm 20+."""
    diferenca = uf_validada - municipio_validado
    if diferenca < 0:
        raise ValueError("Códigos municipais válidos excedem as UFs empregadoras reconhecidas.")
    if _tem_celula_pequena(municipio_validado, diferenca):
        return None
    return round(100 * municipio_validado / registros, 2)


def _tem_celula_pequena(*contagens: int) -> bool:
    """Informa se uma partição ou conjunto de células contém valor abaixo do limiar."""
    if any(contagem < 0 for contagem in contagens):
        raise ValueError("Contagens negativas não são válidas para supressão estatística.")
    return any(contagem < MINIMO_CELULA for contagem in contagens)


def _particao_percentual_publicavel(numerador: int, complemento: int, denominador: int) -> float | None:
    """Oculta percentuais de uma partição se qualquer célula permitir identificação."""
    if numerador + complemento > denominador:
        raise ValueError("As células excedem o denominador da partição.")
    residual = denominador - numerador - complemento
    if _tem_celula_pequena(numerador, complemento, residual):
        return None
    return round(100 * numerador / denominador, 2) if denominador else None


def diagnosticar(raiz: Path, dtb_ods: Path, uf_json: Path) -> dict:
    raiz = raiz.resolve()
    manifesto = json.loads((raiz / "data/qualidade/cat/manifesto.json").read_text(encoding="utf-8"))
    cenarios = json.loads((raiz / "data/qualidade/cat/simulacao-cenarios-2026.json").read_text(encoding="utf-8"))
    cenario = cenarios["cenarios"]["B"]
    if cenario.get("registros") != 624852:
        raise ValueError("Composição B não reconcilia com 624.852 registros.")
    selecionadas = _origens_b(raiz, manifesto, cenario)
    municipios, ufs_dtb, metadados_dtb = _ler_dtb_ods(dtb_ods)
    ufs, metadados_uf = _ler_uf_api(uf_json)
    if set(ufs) != set(ufs_dtb) or any(
        _normalizar(ufs[codigo]["nome_uf"]) != _normalizar(ufs_dtb[codigo]["nome_uf"])
        for codigo in ufs
    ):
        raise ValueError("Códigos ou nomes de UF da API não reconciliam com a DTV 2025.")

    dominio_nome_uf = {_normalizar(item.get("nome_uf", item.get("nome", ""))): item for item in ufs.values()}
    uf_por_codigo = {codigo: item for codigo, item in ufs.items()}
    contagens: dict[str, Counter] = defaultdict(Counter)
    totais = Counter()
    nome_excecoes = Counter()
    por_uf_p20 = Counter()

    for recurso in selecionadas:
        with zipfile.ZipFile(recurso["caminho_local"]) as bruto_zip:
            csvs = [nome for nome in bruto_zip.namelist() if nome.lower().endswith(".csv")]
            if len(csvs) != 1:
                raise ValueError(f"Esperado um CSV no ZIP {recurso['competencia']}.")
            texto, _ = _decodificar_csv(bruto_zip.read(csvs[0]))
        leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=";", strict=True)
        cabecalho = next(leitor, None)
        if cabecalho is None or len(cabecalho) != 27 or cabecalho[12] != "Munic Empr" or cabecalho[18] != "UF  Munic.  Acidente" or cabecalho[19] != "UF Munic. Empregador":
            raise ValueError(f"Cabeçalho posicional CAT mudou em {recurso['competencia']}.")
        mes = recurso["competencia"]
        linhas = 0
        for numero, linha in enumerate(leitor, start=2):
            if len(linha) != 27:
                raise ValueError(f"Largura inesperada em {mes}, linha {numero}; valores não registrados.")
            linhas += 1
            uf_raw = " ".join(linha[19].split())
            local_raw = " ".join(linha[12].split())
            uf_key = _normalizar(uf_raw)
            codigo_match = _MUNICIPIO_RE.fullmatch(local_raw)
            codigo_origem = codigo_match.group(1) if codigo_match else None
            sigla = uf_por_codigo.get(codigo_origem[:2], {}).get("sigla") if codigo_origem else None
            codigo_seis, nome_local = _parse_codigo_municipio(local_raw, sigla)
            uf_municipio = codigo_seis[:2] if codigo_seis else None
            municipio = municipios.get(codigo_seis) if codigo_seis else None
            uf_encontrada = dominio_nome_uf.get(uf_key)
            esta = contagens[mes]
            totais["registros"] += 1
            if uf_encontrada:
                esta["uf_empregador_validada_por_nome"] += 1
                totais["uf_empregador_validada_por_nome"] += 1
                if uf_municipio:
                    esta["uf_empregador_com_codigo_municipal"] += 1
                    totais["uf_empregador_com_codigo_municipal"] += 1
                    if uf_encontrada["codigo_uf"] == uf_municipio:
                        esta["uf_empregador_concorda_com_prefixo"] += 1
                        totais["uf_empregador_concorda_com_prefixo"] += 1
                    else:
                        esta["uf_empregador_diverge_do_prefixo"] += 1
                        totais["uf_empregador_diverge_do_prefixo"] += 1
                por_uf_p20[(mes, uf_encontrada["codigo_uf"], uf_encontrada["sigla"], uf_encontrada["regiao_brasileira"])] += 1
            elif not uf_raw or uf_key in {"-", "zerado", "nao informado", "nao informada", "ignorado", "0000"}:
                esta["uf_empregador_ausente"] += 1
                totais["uf_empregador_ausente"] += 1
            else:
                esta["uf_empregador_valor_nao_reconhecido"] += 1
                totais["uf_empregador_valor_nao_reconhecido"] += 1

            # P19 permanece bloqueado; apenas estados agregados de concordância
            # com P20 são registrados para comprovar que não serve como eixo.
            uf_ocorrencia = dominio_nome_uf.get(_normalizar(" ".join(linha[18].split())))
            if uf_encontrada and uf_ocorrencia:
                esta["uf_ocorrencia_e_empregador_ambas_validas"] += 1
                totais["uf_ocorrencia_e_empregador_ambas_validas"] += 1
                if uf_encontrada["codigo_uf"] == uf_ocorrencia["codigo_uf"]:
                    esta["uf_ocorrencia_igual_uf_empregador"] += 1
                    totais["uf_ocorrencia_igual_uf_empregador"] += 1
                else:
                    esta["uf_ocorrencia_diferente_uf_empregador"] += 1
                    totais["uf_ocorrencia_diferente_uf_empregador"] += 1

            if codigo_origem == "000000":
                esta["municipio_codigo_marcador_ausencia"] += 1
                totais["municipio_codigo_marcador_ausencia"] += 1
                continue
            if not codigo_seis:
                esta["municipio_codigo_formato_nao_reconhecido"] += 1
                totais["municipio_codigo_formato_nao_reconhecido"] += 1
                continue
            esta["municipio_codigo_seis_digitos"] += 1
            totais["municipio_codigo_seis_digitos"] += 1
            if municipio is None:
                esta["municipio_prefixo_sem_correspondencia_dtb"] += 1
                totais["municipio_prefixo_sem_correspondencia_dtb"] += 1
                continue
            esta["municipio_prefixo_correspondente_unico"] += 1
            totais["municipio_prefixo_correspondente_unico"] += 1
            if uf_municipio != municipio["codigo_uf"]:
                esta["municipio_prefixo_diverge_da_uf_dtb"] += 1
                totais["municipio_prefixo_diverge_da_uf_dtb"] += 1
            if uf_encontrada and uf_encontrada["codigo_uf"] != municipio["codigo_uf"]:
                esta["municipio_dtb_diverge_da_uf_empregador"] += 1
                totais["municipio_dtb_diverge_da_uf_empregador"] += 1
            if nome_local:
                nome_local_norm = _normalizar(nome_local)
                nome_ibge_norm = municipio["nome_normalizado"]
                # A fonte CAT publica rótulos truncados; só aceita comparação exata ou prefixo textual,
                # nunca distância aproximada. O código continua sendo a chave candidata.
                corresponde_nome = nome_ibge_norm == nome_local_norm or nome_ibge_norm.startswith(nome_local_norm)
                if corresponde_nome:
                    esta["municipio_descricao_exata_ou_prefixo"] += 1
                    totais["municipio_descricao_exata_ou_prefixo"] += 1
                else:
                    esta["municipio_descricao_divergente"] += 1
                    totais["municipio_descricao_divergente"] += 1
                    nome_excecoes[(local_raw, municipio["nome"], municipio["codigo_ibge"])] += 1
            else:
                esta["municipio_sem_descricao_publicada"] += 1
                totais["municipio_sem_descricao_publicada"] += 1
        if linhas != recurso["processados"]:
            raise ValueError(f"Contagem de linhas CAT não reconcilia em {mes}: {linhas}.")
        contagens[mes]["registros"] = linhas

    if totais["registros"] != cenario["registros"]:
        raise ValueError(f"Contagem total B divergente: {totais['registros']}.")
    totais["uf_empregador_ausente"] = totais["registros"] - totais["uf_empregador_validada_por_nome"] - totais["uf_empregador_valor_nao_reconhecido"]
    totais["prefixos_municipais_ibge"] = len(municipios)
    # Supressão complementar: sem publicar uma margem mensal validada quando
    # existe exatamente o risco de deduzir uma UF pequena das demais células.
    competencias_uf_suprimidas = {
        mes for (mes, _codigo, _sigla, _regiao), n in por_uf_p20.items()
        if 0 < n < MINIMO_CELULA
    }
    # Se qualquer célula UF-mês for suprimida, também se oculta a margem global
    # de UFs validadas e ambas as percentagens mensais das partições de UF.
    ha_uf_mes_pequena = bool(competencias_uf_suprimidas)
    # Apenas células agregadas de 20+ ficam no resultado detalhado, e somente
    # nas competências sem célula pequena que permitiria reconstrução por soma.
    uf_por_mes = []
    for (mes, codigo, sigla, regiao), n in sorted(por_uf_p20.items()):
        if n >= MINIMO_CELULA and mes not in competencias_uf_suprimidas:
            uf_por_mes.append({"competencia": mes, "codigo_uf": codigo, "sigla": sigla,
                               "regiao_brasileira": regiao, "registros": n})
    # A lista de exceções e a margem agregada de divergências formam uma
    # partição; não publique linhas >=20 se a diferença residual ficar abaixo.
    excecoes_nomes = []
    if nome_excecoes and not _tem_celula_pequena(*nome_excecoes.values()):
        excecoes_nomes = [{"rotulo_origem": chave[0], "nome_dtb": chave[1], "codigo_ibge": chave[2], "registros": n}
                          for chave, n in sorted(nome_excecoes.items())]
    por_competencia_publicavel = {}
    for mes in COMPETENCIAS_B:
        dados = contagens[mes]
        n = dados["registros"]
        n_uf = dados["uf_empregador_validada_por_nome"]
        n_uf_ausente = dados["uf_empregador_ausente"]
        n_uf_nao_reconhecida = n - n_uf - n_uf_ausente
        n_codigo = dados["municipio_prefixo_correspondente_unico"]
        n_codigo_sem_correspondencia = n_uf - n_codigo
        n_nome_divergente = dados["municipio_descricao_divergente"]
        n_nome_concordante = dados["municipio_descricao_exata_ou_prefixo"]
        n_nome_ausente = n_codigo - n_nome_divergente - n_nome_concordante
        if n_uf_nao_reconhecida < 0 or n_codigo_sem_correspondencia < 0 or n_nome_ausente < 0:
            raise ValueError(f"Partição geográfica excede o denominador em {mes}.")
        por_competencia_publicavel[mes] = {
            "uf_empregador_validada_pct": (
                _particao_percentual_publicavel(n_uf, n_uf_ausente, n)
                if mes not in competencias_uf_suprimidas else None
            ),
            "uf_empregador_ausente_pct": (
                _particao_percentual_publicavel(n_uf_ausente, n_uf, n)
                if mes not in competencias_uf_suprimidas else None
            ),
            "municipio_codigo_ibge_correspondente_pct": _percentual_codigo_municipal_publicavel(
                n_uf, n_codigo, n
            ),
            "descricao_municipal_concordante_pct_dos_codigos_validos": _particao_percentual_publicavel(
                n_nome_concordante, n_nome_divergente, n_codigo
            ),
            "descricao_municipal_divergente_pct_dos_codigos_validos": _particao_percentual_publicavel(
                n_nome_divergente, n_nome_concordante, n_codigo
            ),
        }
    dim_uf = [ufs[codigo] for codigo in sorted(ufs)]
    total_uf_nao_reconhecida = (
        totais["registros"]
        - totais["uf_empregador_validada_por_nome"]
        - totais["uf_empregador_ausente"]
    )
    total_codigo_sem_correspondencia = (
        totais["uf_empregador_validada_por_nome"]
        - totais["municipio_prefixo_correspondente_unico"]
    )
    total_nome_ausente = (
        totais["municipio_prefixo_correspondente_unico"]
        - totais["municipio_descricao_divergente"]
        - totais["municipio_descricao_exata_ou_prefixo"]
    )
    if total_codigo_sem_correspondencia < 0 or total_nome_ausente < 0:
        raise ValueError("Partição municipal excede o denominador esperado.")
    uf_total_publicavel = not ha_uf_mes_pequena and not _tem_celula_pequena(
        totais["uf_empregador_validada_por_nome"],
        totais["uf_empregador_ausente"],
        total_uf_nao_reconhecida,
    )
    codigo_total_publicavel = not _tem_celula_pequena(
        totais["municipio_prefixo_correspondente_unico"], total_codigo_sem_correspondencia
    )
    nomes_total_publicaveis = not _tem_celula_pequena(
        totais["municipio_descricao_exata_ou_prefixo"],
        totais["municipio_descricao_divergente"],
        total_nome_ausente,
    )
    ocorrencia_total_publicavel = not _tem_celula_pequena(
        totais["uf_ocorrencia_igual_uf_empregador"],
        totais["uf_ocorrencia_diferente_uf_empregador"],
    )
    total_publicavel = {
        "registros": totais["registros"],
        "uf_empregador_validada_pct": round(100 * totais["uf_empregador_validada_por_nome"] / totais["registros"], 2) if uf_total_publicavel else None,
        "uf_empregador_ausente_pct": round(100 * totais["uf_empregador_ausente"] / totais["registros"], 2) if uf_total_publicavel else None,
        "municipio_codigo_ibge_correspondente": totais["municipio_prefixo_correspondente_unico"] if codigo_total_publicavel else None,
        "municipio_codigo_ibge_correspondente_pct": round(
            100 * totais["municipio_prefixo_correspondente_unico"] / totais["registros"], 2
        ) if codigo_total_publicavel else None,
        "municipio_descricao_concordante": totais["municipio_descricao_exata_ou_prefixo"] if nomes_total_publicaveis else None,
        "municipio_descricao_divergente": totais["municipio_descricao_divergente"] if nomes_total_publicaveis else None,
        "municipio_codigo_formato_nao_reconhecido": (
            totais["municipio_codigo_formato_nao_reconhecido"]
            if totais["municipio_codigo_formato_nao_reconhecido"] >= MINIMO_CELULA else None
        ),
        "uf_ocorrencia_e_empregador_ambas_validas": totais["uf_ocorrencia_e_empregador_ambas_validas"] if ocorrencia_total_publicavel else None,
        "uf_ocorrencia_igual_uf_empregador": totais["uf_ocorrencia_igual_uf_empregador"] if ocorrencia_total_publicavel else None,
        "uf_ocorrencia_diferente_uf_empregador": totais["uf_ocorrencia_diferente_uf_empregador"] if ocorrencia_total_publicavel else None,
    }
    return {
        "esquema": "diagnostico-geografia-cat-b-v1",
        "politica": POLITICA_B,
        "resumo": total_publicavel,
        "por_competencia": por_competencia_publicavel,
        "dimensao_uf_oficial": dim_uf,
        "municipios": {"prefixos_dtb_unicos": metadados_dtb["prefixos_unicos"],
        "cobertura_codigo": totais["municipio_prefixo_correspondente_unico"] if codigo_total_publicavel else None,
        "percentual_codigo": round(100 * totais["municipio_prefixo_correspondente_unico"] / totais["registros"], 2) if codigo_total_publicavel else None,
        "cobertura_nome_exata_ou_prefixo": totais["municipio_descricao_exata_ou_prefixo"] if nomes_total_publicaveis else None,
                       "divergencias_nome_publicaveis": excecoes_nomes},
        "referencias": {
            "consulta_em": date.today().isoformat(),
            "dtb": {**metadados_dtb,
                    "sha256_pacote_zip": _sha256_bytes((raiz / "data/referencias-oficiais/ibge-dtb-2025/DTB_2025.zip").read_bytes())
                    if (raiz / "data/referencias-oficiais/ibge-dtb-2025/DTB_2025.zip").is_file() else None},
            "uf_api": metadados_uf,
        },
        "seguranca": {"minimo_celula_publicada": MINIMO_CELULA,
                      "microdados_persistidos": False,
                      "colunas_pessoais_utilizadas": False,
                      "linha_csv_decodificada_integralmente_em_memoria": True,
                      "campos_nao_alvo": "o parser CSV decodifica a linha de origem para validar largura; seus valores fora de P13, P19 e P20 não são consultados, persistidos, agregados ou exibidos",
                      "valores_uf_ocorrencia": "somente contagens agregadas totais de igualdade com P20; sem valores publicados e mantidos bloqueados"},
    }


def obter_dtb(destino: Path, *, atualizar: bool = False) -> Path:
    destino = destino.resolve()
    if destino.exists() and not atualizar:
        dados = destino.read_bytes()
    else:
        requisicao = urllib.request.Request(DTB_URL, headers={"User-Agent": "CAT-analytics-geography-validation/1.0"})
        with urllib.request.urlopen(requisicao, timeout=60) as resposta:
            if not resposta.geturl().startswith("https://geoftp.ibge.gov.br/"):
                raise ValueError("Download DTV redirecionado para host não oficial.")
            dados = resposta.read()
        destino.parent.mkdir(parents=True, exist_ok=True)
        temporario = destino.with_suffix(destino.suffix + ".tmp")
        temporario.write_bytes(dados)
        temporario.replace(destino)
    if not zipfile.is_zipfile(io.BytesIO(dados)):
        raise ValueError("Arquivo DTV baixado não é ZIP.")
    if _sha256_bytes(dados) != DTB_SHA256_OBSERVADO:
        raise ValueError("Hash do pacote DTV 2025 diverge da referência aprovada; revisão de edição necessária.")
    return destino


def obter_uf_json(destino: Path, *, atualizar: bool = False) -> Path:
    destino = destino.resolve()
    if not destino.exists() or atualizar:
        requisicao = urllib.request.Request(API_UF_URL, headers={"User-Agent": "CAT-analytics-geography-validation/1.0"})
        with urllib.request.urlopen(requisicao, timeout=30) as resposta:
            if not resposta.geturl().startswith("https://servicodados.ibge.gov.br/"):
                raise ValueError("API de localidades redirecionada para host não oficial.")
            bruto = resposta.read()
        destino.parent.mkdir(parents=True, exist_ok=True)
        temporario = destino.with_suffix(destino.suffix + ".tmp")
        temporario.write_bytes(bruto)
        temporario.replace(destino)
    return destino


def _argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--dtb", type=Path, help="Caminho local para RELATORIO_DTB_BRASIL_2025_MUNICIPIOS.ods")
    parser.add_argument("--atualizar-referencias", action="store_true", help="Atualiza DTV e JSON oficial das UFs na área temporária local")
    return parser.parse_args()


def main() -> int:
    args = _argumentos()
    raiz = args.raiz.resolve()
    destino = args.dtb or (raiz / "data/referencias-oficiais/ibge-dtb-2025/RELATORIO_DTB_BRASIL_2025_MUNICIPIOS.ods")
    diretorio_referencia = raiz / "data/referencias-oficiais/ibge-dtb-2025"
    uf_json = diretorio_referencia / "localidades-estados.json"
    if args.atualizar_referencias:
        pacote = obter_dtb(diretorio_referencia / "DTB_2025.zip", atualizar=True)
        with zipfile.ZipFile(pacote) as arquivo:
            nomes = [n for n in arquivo.namelist() if n.rsplit("/", 1)[-1].upper() == "RELATORIO_DTB_BRASIL_2025_MUNICIPIOS.ODS"]
            if len(nomes) != 1:
                raise ValueError("DTV não contém um único relatório municipal esperado.")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(arquivo.read(nomes[0]))
        obter_uf_json(uf_json, atualizar=True)
    elif not destino.exists() or not uf_json.exists():
        raise FileNotFoundError("Referências locais ausentes; rode com --atualizar-referencias para obtê-las.")
    resultado = diagnosticar(raiz, destino, uf_json)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
