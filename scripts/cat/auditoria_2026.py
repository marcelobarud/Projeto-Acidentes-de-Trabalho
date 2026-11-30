"""Audita a publicação ativa de janeiro a setembro de 2026 e emite somente agregados."""

import argparse
from collections import Counter
from copy import deepcopy
import csv
from itertools import zip_longest
import json
from pathlib import Path
import sys
from time import perf_counter

from .auditoria_anatomica import AuditoriaAnatomica, LIMIAR_DIVULGACAO
from .auditoria_campos import AuditoriaCampos
from .auditoria_temporal import AuditoriaTemporal, sobreposicoes
from .pipeline import Area, gravar_json, ler_json, validar
from .transformacao import CAMPOS_SAIDA, LAYOUT, _read_source, fingerprint_linha


COMPETENCIAS = tuple(f"2026-{mes:02d}" for mes in range(1, 10))
RAIZ = Path(__file__).resolve().parents[2]


def registros_origem(reader, variaveis):
    for posicao, valores in enumerate(reader, start=2):
        if not valores:
            continue
        if tuple(valores) == LAYOUT:
            variaveis["cabecalhos_descartados"] += 1
            continue
        if len(valores) != len(LAYOUT):
            raise ValueError(f"Largura da origem diverge no registro lógico {posicao}.")
        yield posicao, valores


def auditar_particao(area, entrada, anatomia, datas_fingerprints, meses):
    bruto = area.localizar(entrada["arquivo_bruto"], area.brutos)
    csv_tratado = area.localizar(entrada["saida"]["caminho"], area.tratados)
    reader, encoding, member = _read_source(bruto)
    mes = entrada["competencia"]
    tempo, campos = AuditoriaTemporal(mes), AuditoriaCampos(mes)
    fingerprints = Counter()
    variaveis = Counter(cabecalhos_descartados=0)
    with csv_tratado.open(encoding="utf-8", newline="") as stream:
        tratado = csv.DictReader(stream, delimiter=";", strict=True)
        if tratado.fieldnames != list(CAMPOS_SAIDA):
            raise ValueError(f"Cabeçalho tratado incompatível em {mes}.")
        for item, linha in zip_longest(registros_origem(reader, variaveis), tratado):
            if item is None or linha is None:
                raise ValueError(f"Contagem da origem diverge do tratado em {mes}.")
            posicao, original = item
            chave_esperada = f"{entrada['sha256']}:{posicao}"
            if (linha["chave_linha_tecnica"] != chave_esperada or linha["competencia_nominal"] != mes
                    or linha["recurso_id"] != entrada["recurso"]):
                raise ValueError(f"Proveniência divergente em {mes}, registro lógico {posicao}.")
            ocorrencia, emissao = tempo.observar(linha)
            anatomia.observar(original, linha)
            campos.observar(original, linha)
            chave = fingerprint_linha(original).digest()
            fingerprints[chave] += 1
            datas = meses.setdefault(ocorrencia, ocorrencia), meses.setdefault(emissao, emissao)
            if datas_fingerprints.setdefault(chave, datas) != datas:
                raise ValueError("As mesmas linhas brutas produziram meses divergentes.")
    contagem = sum(fingerprints.values())
    if contagem != entrada["processados"] or contagem != entrada["lidos"] or entrada["nao_processados"] != 0:
        raise ValueError(f"Contagem da partição não reconciliada em {mes}.")
    dados = {"recurso_id": entrada["recurso"], "arquivo_original": entrada["arquivo_original"],
             "url_oficial": entrada["url"], "coleta_utc": entrada["coleta_utc"],
             "ultima_modificacao_http": entrada.get("last_modified_http"),
             "sha256_bruto": entrada["sha256"], "sha256_tratado": entrada["saida"]["sha256"],
             "bytes_bruto": bruto.stat().st_size, "bytes_tratado": csv_tratado.stat().st_size,
             "origem_ingestao": entrada["origem_ingestao"], "layout": entrada["layout"],
             "colunas_na_origem": len(LAYOUT), "codificacao_origem": encoding, "delimitador_origem": ";",
             "membro_csv": member, "lidos": contagem, "processados": contagem, "rejeitados": 0,
             "ocorrencias_bloqueantes": 0, **variaveis, "temporal": tempo.resultado(),
             "campos": campos.resultado()}
    return dados, fingerprints


def auditar(area):
    # O ponteiro é atômico, e as partições referenciadas não são sobrescritas por outra publicação.
    estado = ler_json(area.manifesto)
    totais = validar(area, estado)
    recursos = estado["recursos"]
    if tuple(r["competencia"] for r in recursos) != COMPETENCIAS:
        raise ValueError("Publique as nove competências de 2026 antes de executar a auditoria.")
    if any(r["status"] != "processado" for r in recursos):
        raise ValueError("Um recurso da janela não tem partição exclusiva. Confira os aliases no manifesto.")
    arquivos, particoes = {}, {}
    datas, meses = {}, {}
    anatomia = AuditoriaAnatomica()
    for entrada in recursos:
        competencia = entrada["competencia"]
        arquivos[competencia], particoes[competencia] = auditar_particao(area, entrada, anatomia, datas, meses)
    repeticoes = sobreposicoes(particoes, datas)
    if sum(m["excedentes"] for m in repeticoes["internas"].values()) != totais["repeticoes_internas_excedentes"]:
        raise ValueError("A auditoria de repetições não reconciliou com a publicação.")
    oficial = ler_json(area.dados / estado["relatorio"]["caminho"])
    for competencia, arquivo in arquivos.items():
        arquivo["advertencias_pipeline"] = oficial["arquivos"][competencia]["avisos"]
    pares = {tuple(p["competencias"]): (p["fingerprints_compartilhados"], p["menor_multiplicidade_somada"])
             for p in repeticoes["pares"]}
    referencia = {tuple(p["competencias"]): (p["linhas_distintas_iguais"], p["menor_multiplicidade_somada"])
                  for p in oficial["sobreposicoes"]}
    if pares != referencia:
        raise ValueError("A auditoria de sobreposições não reconciliou com a publicação.")
    return {"schema_version": 1, "competencias": COMPETENCIAS, "cabecalho_posicional": LAYOUT,
            "contrato": estado["assinatura"]["contrato"],
            "versao_regras": estado["assinatura"]["versao_regras"], "totais_pipeline": totais,
            "arquivos": arquivos, "repeticoes": repeticoes, "anatomia": anatomia.resultado()}


def publicavel(resultado):
    """Retém marginais e remove estratos combinados com frequências pequenas."""
    saida = deepcopy(resultado)
    minimo = LIMIAR_DIVULGACAO
    for arquivo in saida["arquivos"].values():
        # As faixas já explicam o intervalo sem expor combinações raras por número exato de dias.
        arquivo["temporal"].pop("intervalos_dias")
    cruzamentos = ("fingerprints_por_mes_de_ocorrencia", "fingerprints_por_mes_de_emissao")
    for par in saida["repeticoes"]["pares"]:
        for campo in cruzamentos:
            if any(0 < n < minimo for n in par[campo].values()):
                par[campo] = None
    meses = saida["repeticoes"]["distribuicao_temporal_na_janela"]
    for eixo, buckets in meses.items():
        if any(0 < n < minimo for bucket in buckets.values() for n in bucket.values()):
            meses[eixo] = None

    anatomia = saida["anatomia"]
    for bloco in [anatomia["janela"], *anatomia["competencias"].values()]:
        linhas = bloco["tipo_status_elegibilidade_e_grupo"]
        resumo_tipos = {}
        for linha in linhas:
            contagens = resumo_tipos.setdefault(linha["tipo_acidente"], {"registros": 0, "elegiveis": 0,
                                                                        "regioes": Counter(), "status_fora": Counter()})
            n = linha["registros"]
            contagens["registros"] += n
            if linha["elegibilidade"] == "elegivel":
                contagens["elegiveis"] += n
                contagens["regioes"][linha["grupo"]] += n
            else:
                contagens["status_fora"][linha["status"]] += n
        for contagens in resumo_tipos.values():
            for chave in ("regioes", "status_fora"):
                parte = contagens[chave]
                raros = {grupo for grupo, n in parte.items() if n < minimo}
                if len(raros) == 1 and len(parte) > 1:
                    raros.add(min((g for g in parte if g not in raros), key=lambda g: (parte[g], g)))
                contagens[chave] = {"publicados": {g: n for g, n in parte.items() if g not in raros},
                                    "grupos_suprimidos": len(raros)}
        bloco["resumo_por_tipo"] = resumo_tipos
        for nome, chaves in (("tipo_status_elegibilidade_e_grupo", ("tipo_acidente", "status", "elegibilidade")),
                             ("status_elegibilidade_e_grupo", ("status", "elegibilidade"))):
            estratos_raros = {tuple(linha[c] for c in chaves) for linha in bloco[nome] if linha["registros"] < minimo}
            bloco[nome] = [linha for linha in bloco[nome] if tuple(linha[c] for c in chaves) not in estratos_raros]
            bloco[f"{nome}_estratos_suprimidos"] = len(estratos_raros)
    saida["divulgacao"] = {"limiar_cruzamentos": minimo, "nulo": "cruzamento suprimido",
                           "atraso_publicado_em_faixas": True}
    return saida


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--saida", type=Path, help="Grava os agregados em um JSON local.")
    cli.add_argument("--resumo-publicavel", type=Path, help="Grava uma versão com supressão de cruzamentos raros.")
    args = cli.parse_args()
    inicio = perf_counter()
    try:
        resultado = auditar(Area(RAIZ / "data"))
        if args.saida:
            args.saida.parent.mkdir(parents=True, exist_ok=True)
            gravar_json(args.saida, resultado)
        if args.resumo_publicavel:
            args.resumo_publicavel.parent.mkdir(parents=True, exist_ok=True)
            gravar_json(args.resumo_publicavel, publicavel(resultado))
        if not args.saida and not args.resumo_publicavel:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        print(f"Auditoria concluída em {perf_counter() - inicio:.2f} segundos.", file=sys.stderr)
    except (OSError, ValueError, KeyError, csv.Error) as erro:
        print(f"Auditoria bloqueada: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
