"""Gera o PBIP do protótipo a partir do CSV do AEPS e da geometria da silhueta."""

import csv
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "powerbi"
NAME = "Acidentes de Trabalho"
REPORT = PROJECT / f"{NAME}.Report"
MODEL = PROJECT / f"{NAME}.SemanticModel"
DEFINITION = REPORT / "definition"
PAGE_ID = "b4983bd5703bd6dd0011"
CARD_VISUALS = (4, 5, 6)
ANATOMY_VISUAL = 10
DETAIL_VISUAL = 11
SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric/"
DENEB = "deneb7E15AEF80B9E4D4F8E12924291ECE89A"
TABLE = "Acidentes"
MEASURE = "Com CAT registrada"
GEOMETRY = PROJECT / "silhueta.json"


def write_file(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value + "\n", encoding="utf-8")


def write_json(path, schema, document):
    write_file(path, json.dumps({"$schema": SCHEMAS + schema, **document}, ensure_ascii=False, indent=2))


def visual_id(index):
    return f"{index:020x}"


def write_model(rows, mapped):
    write_json(MODEL / "definition.pbism", "item/semanticModel/definitionProperties/1.0.0/schema.json",
               {"version": "4.0", "settings": {}})
    model = MODEL / "definition"
    write_file(model / "database.tmdl", "database\n\tcompatibilityLevel: 1601")
    write_file(model / "model.tmdl", (
        "model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tsourceQueryCulture: pt-BR\n\nref table Acidentes"
    ))
    columns = {
        "Ano": "int64", "RegiaoId": "string", "Região": "string", "Parte do corpo": "string",
        "Motivo": "string", "Quantidade": "int64", "Na silhueta": "boolean",
    }
    measures = {
        MEASURE: "SUM(Acidentes[Quantidade])",
        "Na figura": f"CALCULATE([{MEASURE}], Acidentes[Na silhueta] = TRUE())",
        "Fora da figura": f"CALCULATE([{MEASURE}], Acidentes[Na silhueta] = FALSE())",
        "% do recorte": (
            f"DIVIDE([{MEASURE}], CALCULATE([{MEASURE}], REMOVEFILTERS(Acidentes[RegiaoId], "
            "Acidentes[Região], Acidentes[Parte do corpo], Acidentes[Na silhueta])))"
        ),
    }
    lines = ["table Acidentes", ""]
    for name, formula in measures.items():
        number_format = "0.0%" if name == "% do recorte" else "#,0"
        lines.extend([f"\tmeasure '{name}' = {formula}", f"\t\tformatString: {number_format}", ""])
    for name, datatype in columns.items():
        lines.extend([f"\tcolumn '{name}'", f"\t\tdataType: {datatype}", "\t\tsummarizeBy: none",
                      f"\t\tsourceColumn: {name}", ""])
    lines.extend([
        "\tpartition Acidentes = m", "\t\tmode: import", "\t\tsource =",
        "\t\t\t\t#table(",
        '\t\t\t\t\ttype table [Ano = Int64.Type, RegiaoId = text, #"Região" = text, #"Parte do corpo" = text,',
        '\t\t\t\t\t\tMotivo = text, Quantidade = Int64.Type, #"Na silhueta" = logical],',
        "\t\t\t\t\t{",
    ])
    for index, row in enumerate(rows):
        fields = [row[key].replace('"', '""') for key in ("regiao_id", "regiao", "parte_corpo", "motivo")]
        values = [str(int(row["ano"])), *(f'"{value}"' for value in fields), str(int(row["quantidade"])),
                  "true" if row["regiao_id"] in mapped else "false"]
        suffix = "," if index < len(rows) - 1 else ""
        lines.append("\t\t\t\t\t\t{" + ", ".join(values) + "}" + suffix)
    lines.extend(["\t\t\t\t\t}", "\t\t\t\t)"])
    write_file(model / "tables" / "Acidentes.tmdl", "\n".join(lines))


def transform_path(path, offset, mirror=False):
    """Converte um caminho SVG absoluto para a posição na página do visual."""
    def coordinate(match):
        x, y = map(int, match.groups())
        return f"{offset + (200 - x if mirror else x) * 1.13:g} {16 + y * 1.13:g}"

    return re.sub(r"(\d+) (\d+)", coordinate, path)


def vega_spec(geometry):
    paths = {}
    for offset, view in ((52, "frente"), (352, "costas")):
        for region, path, mirror in geometry["comum"] + geometry[view]:
            paths[region] = paths.get(region, "") + " " + transform_path(path, offset)
            if mirror:
                paths[region] += " " + transform_path(path, offset, mirror=True)
    positions = [
        {"x": 165, "y": 421, "label": "Anterior"},
        {"x": 465, "y": 421, "label": "Posterior"},
    ]
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json",
        "width": 625, "height": 435, "padding": 0, "autosize": "none",
        "signals": [{"name": "contornos", "value": paths}],
        "data": [
            {"name": "dataset"},
            {"name": "regioesVisiveis", "source": "dataset", "transform": [
                {"type": "filter", "expr": "isValid(contornos[datum.RegiaoId])"},
            ]},
            {"name": "legendas", "values": positions},
        ],
        "scales": [{
            "name": "intensidade", "type": "sqrt", "zero": True, "nice": False,
            "domain": {"data": "regioesVisiveis", "field": MEASURE},
            "range": ["#DCEFEB", "#00635E"],
        }],
        "marks": [
            {"name": "silhueta", "type": "path", "from": {"data": "regioesVisiveis"}, "encode": {
                "update": {
                    "path": {"signal": "contornos[datum.RegiaoId]"},
                    "fill": {"scale": "intensidade", "field": MEASURE},
                    "fillOpacity": {"signal": "datum.__selected__ === 'off' ? 0.35 : 1"},
                    "stroke": {"value": "#FFFFFF"}, "strokeWidth": {"value": 2.5},
                    "cursor": {"value": "pointer"},
                    "tooltip": {"signal": "{'Região': datum['Região'], 'Com CAT registrada': "
                                "replace(format(datum['Com CAT registrada'], ',.0f'), /,/g, '.'), "
                                "'% do recorte': replace(format(datum['% do recorte'], '.1%'), '.', ',')}"},
                },
                "hover": {"stroke": {"value": "#143338"}, "strokeWidth": {"value": 2.8}},
            }},
            {"type": "text", "interactive": False, "from": {"data": "legendas"}, "encode": {"update": {
                "x": {"field": "x"}, "y": {"field": "y"}, "text": {"field": "label"},
                "align": {"value": "center"}, "fill": {"value": "#48646A"},
                "fontSize": {"value": 13}, "fontWeight": {"value": 600},
            }}},
        ],
    }


def literal(value):
    if isinstance(value, str):
        value = "'" + value.replace("'", "''") + "'"
    elif type(value) is int:
        value = f"{value}D"
    else:
        value = json.dumps(value)
    return {"expr": {"Literal": {"Value": value}}}


def projection(name, kind="Column"):
    return {
        "field": {kind: {"Expression": {"SourceRef": {"Entity": TABLE}}, "Property": name}},
        "queryRef": f"{TABLE}.{name}", "nativeQueryRef": name,
    }


def container(visual_type, roles=None, objects=None, chrome=None, sort=None):
    visual = {"visualType": visual_type, "drillFilterOtherVisuals": True}
    if roles:
        visual["query"] = {"queryState": {role: {"projections": fields} for role, fields in roles.items()}}
        if sort:
            visual["query"]["sortDefinition"] = {"sort": [{"field": sort["field"], "direction": "Descending"}]}
    if objects:
        visual["objects"] = objects
    if chrome:
        visual["visualContainerObjects"] = chrome
    return visual


def text(value, size, color="#173139", bold=False):
    style = {"fontFamily": "Segoe UI", "fontSize": f"{size}pt", "color": color}
    if bold:
        style["fontWeight"] = "bold"
    return container("textbox", objects={"general": [{"properties": {"paragraphs": [
        {"textRuns": [{"value": value, "textStyle": style}]},
    ]}}]})


def caption(value):
    return {"title": [{"properties": {"show": literal(True), "text": literal(value)}}]}


def card(name):
    return container("card", {"Values": [projection(name, "Measure")]}, objects={
        "labels": [{"properties": {"fontSize": literal(29), "labelDisplayUnits": literal(1)}}],
        "categoryLabels": [{"properties": {"fontSize": literal(11)}}],
    })


def write_report(geometry):
    write_json(PROJECT / f"{NAME}.pbip", "pbip/pbipProperties/1.0.0/schema.json", {
        "version": "1.0", "artifacts": [{"report": {"path": REPORT.name}}],
        "settings": {"enableAutoRecovery": True},
    })
    write_json(REPORT / "definition.pbir", "item/report/definitionProperties/2.0.0/schema.json", {
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{MODEL.name}"}},
    })
    prefix = "item/report/definition/"
    write_json(DEFINITION / "version.json", prefix + "versionMetadata/1.0.0/schema.json", {"version": "2.0.0"})
    write_json(DEFINITION / "report.json", prefix + "report/3.0.0/schema.json", {
        "themeCollection": {"baseTheme": {
            "name": "CY24SU10", "type": "SharedResources",
            "reportVersionAtImport": {"visual": "2.4.0", "report": "3.0.0", "page": "2.0.0"},
        }},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [
            {"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"},
        ]}],
        "publicCustomVisuals": [DENEB],
    })
    write_json(DEFINITION / "pages" / "pages.json", prefix + "pagesMetadata/1.0.0/schema.json",
               {"pageOrder": [PAGE_ID], "activePageName": PAGE_ID})
    folder = DEFINITION / "pages" / PAGE_ID
    write_json(folder / "page.json", prefix + "page/2.0.0/schema.json", {
        "name": PAGE_ID, "displayName": "Mapa corporal", "displayOption": "FitToPage", "width": 1280, "height": 800,
        "visualInteractions": [
            {"source": visual_id(ANATOMY_VISUAL), "target": visual_id(index), "type": "NoFilter"}
            for index in CARD_VISUALS
        ] + [
            {"source": visual_id(ANATOMY_VISUAL), "target": visual_id(DETAIL_VISUAL), "type": "DataFilter"},
        ],
    })
    value = projection(MEASURE, "Measure")
    share = projection("% do recorte", "Measure")
    fields = [projection("Região"), projection("Parte do corpo"), value, share]
    table = container("tableEx", {"Values": fields}, objects={
        "columnHeaders": [{"properties": {
            "columnAdjustment": literal("fixedWidth"), "autoSizeColumnWidth": literal(False),
        }}],
        "columnWidth": [
            {"properties": {"value": literal(width)}, "selector": {"metadata": field["queryRef"]}}
            for field, width in zip(fields, [128, 204, 112, 96], strict=True)
        ],
        "values": [{"properties": {"wordWrap": literal(True)}}],
    }, chrome=caption("Detalhamento por parte atingida"), sort=value)
    anatomy = container(DENEB, {"dataset": [projection("RegiaoId"), projection("Região"), value, share]},
                        objects={"vega": [{"properties": {
                            "provider": literal("vega"), "jsonSpec": literal(json.dumps(vega_spec(geometry), ensure_ascii=False)),
                            "jsonConfig": literal("{}"), "enableSelection": literal(True),
                            "enableTooltips": literal(False),
                        }}]})
    slicer = container("slicer", {"Values": [projection("Motivo")]}, objects={
        "data": [{"properties": {"mode": literal("Dropdown")}}],
    })
    items = [
        (24, 12, 790, 37, text("SEGURANÇA E SAÚDE DO TRABALHO   ·   BRASIL 2025", 11, "#006765", True)),
        (24, 49, 840, 62, text("Onde acontecem as lesões?", 30, bold=True)),
        (24, 111, 1228, 39, text("Acidentes de trabalho por região do corpo atingida", 13, "#48646A")),
        (24, 151, 275, 92, card(MEASURE)),
        (317, 151, 235, 92, card("Na figura")),
        (570, 151, 235, 92, card("Fora da figura")),
        (864, 163, 389, 75, slicer),
        (24, 249, 616, 44, text("Mapa corporal", 18, bold=True)),
        (24, 289, 640, 31, text("Clique em uma região. Cor mais escura indica maior quantidade.", 10, "#48646A")),
        (24, 320, 636, 439, anatomy),
        (679, 249, 574, 507, table),
        (24, 760, 1228, 35, text("AEPS 2025 · Tabela 31.11 · Dados preliminares · As duas vistas compartilham a contagem por região.", 10, "#48646A")),
    ]
    for index, (x, y, width, height, visual) in enumerate(items, start=1):
        identifier = visual_id(index)
        write_json(folder / "visuals" / identifier / "visual.json", prefix + "visualContainer/2.4.0/schema.json", {
            "name": identifier,
            "position": {"x": x, "y": y, "z": index * 1000, "width": width, "height": height, "tabOrder": index * 1000},
            "visual": visual,
        })


def main():
    with (ROOT / "data" / "aeps_2025_partes_corpo.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))
    mapped = {region for shapes in geometry.values() for region, _, _ in shapes}
    write_model(rows, mapped)
    write_report(geometry)


if __name__ == "__main__":
    main()
