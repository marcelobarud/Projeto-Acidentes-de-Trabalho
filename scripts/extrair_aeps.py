"""Gera os dados agregados do protótipo a partir da tabela 31.11 do AEPS 2025."""

import csv
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


SOURCE_URL = (
    "https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/"
    "copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/"
    "31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-"
    "segundo-a-parte-do-corpo-atingida-2013-2019"
)
OUTPUT = Path(__file__).resolve().parents[1] / "data"
MOTIVES = ("Típico", "Trajeto", "Doença do trabalho")
REGIONS = {
    "Cabeca": ("Cabeça e face", (
        "Crânio", "Ouvido", "Olho", "Nariz", "Boca", "Mandíbula", "Face, Partes Múltiplas",
        "Cabeça, Partes Múltiplas", "Cabeça, Não informado",
    )),
    "Pescoco": ("Pescoço", ("Pescoço",)),
    "Ombros": ("Ombros", ("Ombro",)),
    "Bracos": ("Braços e punhos", (
        "Braço (Entre o Punho e o Ombro)", "Braço (Acima do Cotovelo)", "Cotovelo",
        "Antebraço", "Punho",
    )),
    "Maos": ("Mãos e dedos", ("Mão", "Dedo")),
    "Tronco": ("Tórax e abdome", ("Tórax", "Abdome")),
    "Dorso": ("Dorso e coluna", ("Dorso",)),
    "Quadris": ("Quadris", ("Quadris",)),
    "Pernas": ("Pernas", (
        "Perna (Entre o Tornozelo e a Pélvis)", "Coxa",
        "Perna (do Tornozelo, Exclusive, ao Joelho, Exclusive)",
    )),
    "Joelhos": ("Joelhos", ("Joelho",)),
    "Pes": ("Pés e tornozelos", ("Articulação do Tornozelo", "Pé", "Artelho")),
    "Superiores": ("Membros superiores sem parte específica", (
        "Membros Superiores, Partes Múltiplas", "Membros Superiores, Não Informado",
    )),
    "Inferiores": ("Membros inferiores sem parte específica", (
        "Membros Inferiores, Partes Múltiplas", "Membros Inferiores, Não Informado",
    )),
    "TroncoGeral": ("Tronco sem parte específica", ("Tronco, Parte Múltiplas", "Trono, Não Informado")),
    "Multiplas": ("Partes múltiplas", ("Partes Múltiplas",)),
    "Sistemas": ("Sistemas e aparelhos", (
        "Sistemas e Aparelhos", "Aparelho Circulatório", "Aparelho Respiratório",
        "Sistema Nervoso", "Aparelho Digestivo", "Aparelho Gênito-Urinário",
        "Sistema Músculo-Esquelético", "Sistemas e Aparelhos, Não Informado",
    )),
    "SemLocal": ("Localização da lesão não informada", ("Localização da lesão, Não Informado",)),
}


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        if tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def extract(html):
    parser = TableRows()
    parser.feed(html)
    rows = [
        (row[0], [int(value.replace(".", "")) if value != "-" else 0 for value in row[1:]])
        for row in parser.rows
        if len(row) == 7 and all(re.fullmatch(r"[\d.]+|-", value) for value in row[1:])
    ]
    if not rows or rows[0][0] != "Total":
        raise ValueError("A linha de total da tabela 31.11 não foi encontrada.")

    _, totals = rows[0]
    if [sum(row[1][i] for row in rows[1:]) for i in range(6)] != totals:
        raise ValueError("Os detalhes da tabela não reconciliam com os totais oficiais.")

    mapping = {
        category: (region_id, label)
        for region_id, (label, categories) in REGIONS.items()
        for category in categories
    }
    records = []
    for part, (total, registered, typical, commute, illness, unregistered) in rows[1:]:
        if total != registered + unregistered or registered != typical + commute + illness:
            raise ValueError(f"Contagens inconsistentes para {part!r}.")
        if part == "Ignorado" and registered == 0:
            continue
        short_name = part.split(" (", 1)[0]
        region = mapping.get(part) or mapping.get(short_name)
        if region is None:
            raise ValueError(f"Falta mapear a categoria {part!r}.")
        region_id, region_label = region
        for motive, count in zip(MOTIVES, (typical, commute, illness), strict=True):
            records.append({
                "ano": 2025,
                "regiao_id": region_id,
                "regiao": region_label,
                "parte_corpo": part,
                "motivo": motive,
                "quantidade": count,
            })
    return records, totals[1], totals[-1]


def main():
    request = Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        records, registered, unregistered = extract(response.read().decode("utf-8"))

    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT / "aeps_2025_partes_corpo.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    metadata = {
        "fonte_url": SOURCE_URL,
        "preliminar": True,
        "total_com_cat": registered,
        "total_sem_cat": unregistered,
        "registros": records,
    }
    (OUTPUT / "aeps_2025_partes_corpo.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(records)} linhas exportadas. Com CAT: {registered}. Sem CAT: {unregistered}.")


if __name__ == "__main__":
    main()
