"""Perfila arquivos CAT locais, emitindo somente estatísticas e metadados."""

import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from functools import lru_cache
from hashlib import file_digest, sha256
import csv
import io
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile


NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
UF = dict(zip(
    "11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(),
    "rondonia|acre|amazonas|roraima|para|amapa|tocantins|maranhao|piaui|ceara|rio grande do norte|"
    "paraiba|pernambuco|alagoas|sergipe|bahia|minas gerais|espirito santo|rio de janeiro|sao paulo|"
    "parana|santa catarina|rio grande do sul|mato grosso do sul|mato grosso|goias|distrito federal".split("|"),
    strict=True,
))
UF_NAMES = frozenset(UF.values())
MISSING = {"", "-", "0", "0000", "0000/00", "00/00/0000", "em branco", "nao informado", "nao informada",
           "ignorado", "zerado", "{n class}"}
SELECTED = {
    "dataacidente", "dataemissaocat", "dataafastamento", "datadespachobeneficio", "datanascimento",
    "partecorpoatingida", "naturezadalesao", "agentecausadoracidente", "tipodoacidente",
    "tipodacat", "cbo", "cnae20empregador", "cid10", "sexo", "indicaobitoacidente", "indicaobito",
    "indicaacidente", "municempr", "municseg", "ufmunicacidente", "ufmunicempregador", "ufmunicsegurado",
    "localacidente", "lateralidade",
}


@lru_cache(maxsize=4096)
def folded(value):
    plain = unicodedata.normalize("NFKD", value.casefold())
    return "".join(character for character in plain if not unicodedata.combining(character))


def field_key(name):
    return re.sub(r"[^a-z0-9]", "", folded(name))


def missing(value):
    return folded(value.strip()) in MISSING


@lru_cache(maxsize=65_536)
def parse_date(value, excel):
    value = value.strip()
    if missing(value):
        return "ausente", None
    try:
        if match := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value):
            day, month, year = map(int, match.groups())
            return "dia", date(year, month, day).isoformat()
        if re.fullmatch(r"\d{4}-\d\d-\d\d", value):
            return "dia", date.fromisoformat(value).isoformat()
        if match := re.fullmatch(r"(\d{4})[/\-]?(\d\d)", value):
            year, month = map(int, match.groups())
            return "mes", date(year, month, 1).isoformat()[:7]
        if excel and re.fullmatch(r"\d{5}(?:\.0+)?", value):
            return "dia", (date(1899, 12, 30) + timedelta(days=int(float(value)))).isoformat()
    except ValueError:
        pass
    return "invalida", None


def csv_contents(path):
    if path.suffix.lower() == ".zip":
        with ZipFile(path) as archive:
            members = [name for name in archive.namelist() if name.lower().endswith(".csv")]
            if len(members) != 1:
                raise ValueError(f"Esperado um CSV em {path.name}.")
            return archive.read(members[0]), members[0]
    return path.read_bytes(), path.name


def xlsx_rows(archive, member):
    strings = []
    if "xl/sharedStrings.xml" in archive.namelist():
        with archive.open("xl/sharedStrings.xml") as stream:
            for _, element in ET.iterparse(stream, events=("end",)):
                if element.tag == NS + "si":
                    strings.append("".join(text.text or "" for text in element.iter(NS + "t")))
                    element.clear()
    with archive.open(member) as stream:
        for _, row in ET.iterparse(stream, events=("end",)):
            if row.tag != NS + "row":
                continue
            cells = []
            for cell in row.findall(NS + "c"):
                column = 0
                for letter in re.match(r"[A-Z]+", cell.attrib["r"]).group(0):
                    column = column * 26 + ord(letter) - ord("A") + 1
                value = cell.findtext(NS + "v") or ""
                if cell.get("t") == "s" and value:
                    value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(text.text or "" for text in cell.iter(NS + "t"))
                cells.extend([""] * (column - len(cells) - 1))
                cells.append(value)
            yield cells
            row.clear()


def geography(row, indices, stats, pairs):
    def get(key):
        return folded(row[indices[key][0]].strip()) if indices[key] else ""

    employer = get("ufmunicempregador")
    event = get("ufmunicacidente")
    if event in UF_NAMES and employer in UF_NAMES:
        stats["ambas_ufs_no_dominio"] += 1
        stats["ufs_iguais"] += event == employer
        pairs[(employer, event)] += 1
    if code := re.match(r"([0-9]{2})[0-9]{4,5}(?=\s|-|$)", get("municempr")):
        municipal_uf = UF.get(code[1])
        if municipal_uf:
            stats["municipio_com_prefixo_ibge"] += 1
            if employer in UF_NAMES:
                stats["prefixo_e_uf_empregador_validos"] += 1
                stats["prefixo_igual_uf_empregador"] += municipal_uf == employer
            if event in UF_NAMES:
                stats["prefixo_e_uf_acidente_validos"] += 1
                stats["prefixo_igual_uf_acidente"] += municipal_uf == event


def profile_rows(header, records, excel=False):
    keys = [field_key(name) for name in header]
    indices = defaultdict(list)
    selected = {}
    for index, key in enumerate(keys):
        indices[key].append(index)
        if key in SELECTED:
            selected[index] = Counter()
    dates = {
        index: Counter() for index in selected
        if keys[index] in {"dataacidente", "dataemissaocat"}
    }
    regional_stats, regional_pairs = Counter(), Counter()
    repeats = Counter()
    body_labels = set()
    body_width = 0
    kinds = Counter()
    malformed = 0
    for row in records:
        if excel and len(row) < len(header):
            row.extend([""] * (len(header) - len(row)))
        if not any(value.strip() for value in row):
            continue
        if len(row) != len(header):
            malformed += 1
            continue
        # A chave é transitória e não sai da memória do processo.
        repeats[sha256(json.dumps(row, ensure_ascii=False).encode("utf-8")).digest()] += 1
        for index, stats in selected.items():
            raw = row[index]
            value = raw.strip()
            if not value:
                stats["vazios"] += 1
            elif missing(value):
                stats["marcadores"] += 1
            if index in dates:
                kind, interpreted = parse_date(value, excel)
                stats[kind] += 1
                if interpreted:
                    dates[index][interpreted] += 1
            if keys[index] == "partecorpoatingida" and not missing(value):
                body_labels.add(value)
                body_width = max(body_width, len(value))
            if keys[index] == "tipodoacidente":
                normalized = folded(value)
                if normalized in ("tipico", "trajeto", "doenca"):
                    kinds[normalized] += 1
                else:
                    kinds["outros_ou_ausentes"] += 1
        geography(row, indices, regional_stats, regional_pairs)

    fields = []
    for index, stats in selected.items():
        info = {"posicao": index + 1, "cabecalho": header[index],
                "vazios": stats["vazios"], "marcadores": stats["marcadores"]}
        if index in dates:
            counts = dates[index]
            by_month = Counter()
            for value, count in counts.items():
                by_month[value[:7]] += count
            info["datas"] = {
                "registros_dia": stats["dia"], "registros_mes": stats["mes"], "invalidas": stats["invalida"],
                "minimo": min(counts, default=None), "maximo": max(counts, default=None),
                "valores_distintos": len(counts), "por_mes": dict(sorted(by_month.items())),
            }
            if keys[index] == "dataemissaocat":
                info["datas"]["por_dia"] = {value: counts[value] for value in sorted(counts) if len(value) == 10}
        fields.append(info)
    return {
        "cabecalhos": header, "colunas": len(header), "linhas": sum(repeats.values()), "linhas_malformadas": malformed,
        "excedentes_exatos": sum(count - 1 for count in repeats.values()), "campos": fields,
        "parte_corpo": {"rotulos_distintos": len(body_labels), "largura_maxima_apos_aparar": body_width},
        "tipos_de_acidente": dict(kinds), "geografia": dict(regional_stats),
        "pares_uf_frequentes": [
            {"uf_empregador": employer, "uf_acidente": event, "linhas": count}
            for (employer, event), count in regional_pairs.most_common(5) if count >= 10
        ],
    }


def profile(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    base = {"arquivo": path.name, "bytes_fonte": path.stat().st_size, "sha256": digest}
    if path.suffix.lower() == ".xlsx":
        with ZipFile(path) as archive:
            sheets = [name for name in archive.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name)]
            if len(sheets) != 1:
                raise ValueError(f"Esperada uma folha na amostra XLSX: {path.name}.")
            rows = xlsx_rows(archive, sheets[0])
            for number, row in enumerate(rows, 1):
                if {"dataacidente", "dataemissaocat"} <= {field_key(value) for value in row}:
                    break
                if number == 10:
                    raise ValueError(f"Cabeçalho não confirmado no XLSX: {path.name}.")
            else:
                raise ValueError(f"Cabeçalho não confirmado no XLSX: {path.name}.")
            return {**base, "formato": "XLSX", "folha": sheets[0], "linha_cabecalho": number,
                    **profile_rows(row, rows, excel=True)}
    raw, member = csv_contents(path)
    try:
        encoding = "UTF-8 com BOM" if raw.startswith(b"\xef\xbb\xbf") else "UTF-8"
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        encoding = "Windows-1252"
        decoded = raw.decode("cp1252")
    records = csv.reader(io.StringIO(decoded, newline=""), delimiter=";", strict=True)
    return {**base, "formato": "CSV", "membro": member, "bytes_csv": len(raw),
            "codificacao": encoding, "delimitador": ";", **profile_rows(next(records), records)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivos", type=Path, nargs="+", help="CSV, ZIP ou XLSX oficiais salvos fora do Git")
    result = [profile(path) for path in parser.parse_args().arquivos]
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
