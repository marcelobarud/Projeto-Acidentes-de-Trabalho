"""Compara composições da CAT sem alterar publicações ou gravar microdados."""

import argparse
from collections import Counter
import csv
from datetime import date
import hashlib
from itertools import combinations, zip_longest
import json
from pathlib import Path
import stat
import sys

from .auditoria_2026 import COMPETENCIAS, RAIZ, registros_origem
from .pipeline import Area, gravar_json, ler_json, validar
from .transformacao import CAMPOS_SAIDA, _TIPOS_ACIDENTE, _fold, _read_source, fingerprint_linha


INCLUSAO_INTEGRAL = {"2026-06": "2026-05", "2026-07": "2026-05"}
COLUNAS_PROJECAO = (
    "recurso_id", "posicao_linha_origem", "competencia_nominal", "data_acidente", "data_emissao_cat",
    "tipo_acidente_original", "grupo_anatomico", "subregiao_anatomica", "status_mapeamento_anatomico",
    "regiao_visualizavel", "sexo_original", "faixa_etaria_na_ocorrencia", "cnae_codigo", "cbo_codigo",
    "natureza_lesao_original", "agente_causador_original", "indicador_obito_acidente",
)
GRUPOS = {"Cabeca", "Bracos", "Pescoco", "Maos", "Ombros", "Tronco", "Dorso", "Quadris", "Pernas", "Joelhos", "Pes"}
STATUS_ANATOMIA = {"correspondencia_inequivoca", "regiao_ampla", "partes_multiplas", "sistema_aparelho",
                   "lesao_sem_localizacao", "ausente", "sem_correspondencia", "categoria_generica", "ambiguo"}


def fonte_por_dia(distribuicoes):
    """Prefere o lote do mês de emissão; na falta, o anterior mais próximo, depois o primeiro posterior."""
    opcoes = {}
    for competencia, dias in sorted(distribuicoes.items()):
        for dia, registros in dias.items():
            if registros <= 0:
                continue
            if len(dia) != 10 or date.fromisoformat(dia).isoformat() != dia:
                raise ValueError("A referência contém dia de emissão inválido.")
            opcoes.setdefault(dia, []).append(competencia)
    selecionadas = {}
    for dia, meses in sorted(opcoes.items()):
        anteriores = [mes for mes in meses if mes <= dia[:7]]
        selecionadas[dia] = max(anteriores) if anteriores else min(meses)
    return selecionadas


class TamanhoCsv:
    def __init__(self):
        self.bytes = 0

    def write(self, texto):
        tamanho = len(texto.encode("utf-8"))
        self.bytes += tamanho
        return tamanho


class Resumo:
    def __init__(self):
        self.tamanho = TamanhoCsv()
        self.csv = csv.writer(self.tamanho, delimiter=";", lineterminator="\n")
        self.csv.writerow(COLUNAS_PROJECAO)
        self.recursos = Counter()
        self.datas = {"emissao_por_dia": Counter(), "emissao_por_mes": Counter(), "ocorrencia_por_mes": Counter()}
        self.precisao = Counter()
        self.motivos = Counter()
        self.status = Counter()
        self.regioes = Counter()
        self.visual_por_motivo = Counter()
        self.demografia = Counter()
        self.ocorrencias_antes_de_2026 = 0
        self.ocorrencias_em_2026 = 0

    def observar(self, mes, linha):
        self.recursos[mes] += 1
        emissao, ocorrencia = linha["data_emissao_cat"], linha["data_acidente"]
        self.datas["emissao_por_mes"][emissao[:7] or "sem_mes"] += 1
        self.datas["ocorrencia_por_mes"][ocorrencia[:7] or "sem_mes"] += 1
        if len(emissao) == 10:
            self.datas["emissao_por_dia"][emissao] += 1
        self.precisao["emissao_sem_dia"] += len(emissao) != 10
        self.precisao["ocorrencia_sem_dia"] += len(ocorrencia) != 10
        if ocorrencia:
            self.ocorrencias_antes_de_2026 += ocorrencia[:4] < "2026"
            self.ocorrencias_em_2026 += ocorrencia[:4] == "2026"
        motivo = _TIPOS_ACIDENTE.get(_fold(linha["tipo_acidente_original"]), "desconhecido_ou_ausente")
        self.motivos[motivo] += 1
        status = linha["status_mapeamento_anatomico"]
        self.status[status if status in STATUS_ANATOMIA else "desconhecido"] += 1
        if linha["regiao_visualizavel"] == "sim":
            grupo = linha["grupo_anatomico"]
            if grupo not in GRUPOS:
                raise ValueError("Registro elegível sem região visual homologada.")
            self.regioes[grupo] += 1
            self.visual_por_motivo[motivo] += 1
        sexo = linha["sexo_original"].casefold() in {"masculino", "feminino"}
        faixa = linha["faixa_etaria_na_ocorrencia"] in {"0–17", "18–29", "30–39", "40–49", "50–59", "60+"}
        self.demografia.update(sexo_util=sexo, faixa_calculavel=faixa, ambos_sem_dado_util=not sexo and not faixa)
        self.csv.writerow(linha[campo] for campo in COLUNAS_PROJECAO)

    def resultado(self):
        registros = sum(self.recursos.values())
        visual = sum(self.regioes.values())
        return {"registros": registros, "registros_por_recurso_nominal": self.recursos,
                "datas": self.datas, "precisao": self.precisao, "ocorrencias_antes_de_2026": self.ocorrencias_antes_de_2026,
                "ocorrencias_em_2026": self.ocorrencias_em_2026, "tipos_acidente": self.motivos,
                "anatomia_por_status": self.status, "regioes_visuais": self.regioes,
                "visualizaveis_por_tipo": self.visual_por_motivo, "elegiveis_silhueta": visual,
                "fora_da_silhueta": registros - visual, "demografia": self.demografia,
                "bytes_projecao_csv": self.tamanho.bytes}


def verificar_inclusao(particoes, cadeia):
    pares = []
    for menor, maior in cadeia:
        a, b = particoes[menor], particoes[maior]
        faltam = sum((a - b).values())
        pares.append({"recurso_nominal_contido": menor, "recurso_nominal_abrangente": maior,
                      "fingerprints_compartilhados": len(a.keys() & b.keys()),
                      "menor_multiplicidade_somada": sum(a.values()) - faltam,
                      "registros_sem_cobertura_no_abrangente": faltam})
    return pares


def estatisticas_repeticao(particoes, referencia):
    frequencia, presencas = Counter(), Counter()
    excedentes_internos = 0
    for particao in particoes.values():
        frequencia.update(particao)
        presencas.update(particao.keys())
        excedentes_internos += sum(particao.values()) - len(particao)
    deficit = referencia - frequencia
    return {"fingerprints_distintos": len(frequencia), "fingerprints_compartilhados": sum(n > 1 for n in presencas.values()),
            "excedentes_internos": excedentes_internos,
            "excedentes_de_presenca_entre_recursos": sum(frequencia.values()) - len(frequencia) - excedentes_internos,
            "fingerprints_ausentes_frente_ao_integral": len(referencia.keys() - frequencia.keys()),
            "multiplicidade_deficit_frente_ao_maximo_por_recurso": sum(deficit.values())}


def linhas_da_fonte(area, entrada):
    bruto = area.localizar(entrada["arquivo_bruto"], area.brutos)
    tratado = area.localizar(entrada["saida"]["caminho"], area.tratados)
    originais, _, _ = _read_source(bruto)
    with tratado.open(encoding="utf-8", newline="") as stream:
        leitor = csv.DictReader(stream, delimiter=";", strict=True)
        if leitor.fieldnames != list(CAMPOS_SAIDA):
            raise ValueError("Cabeçalho tratado fora do contrato.")
        for item, linha in zip_longest(registros_origem(originais, Counter()), leitor):
            if item is None or linha is None:
                raise ValueError("A quantidade de linhas do CSV diverge da origem.")
            posicao, valores = item
            if (linha["chave_linha_tecnica"] != f"{entrada['sha256']}:{posicao}"
                    or linha["competencia_nominal"] != entrada["competencia"]
                    or linha["recurso_id"] != entrada["recurso"]):
                raise ValueError("A chave técnica do CSV diverge da origem.")
            yield fingerprint_linha(valores).digest(), linha


def validar_referencia(entradas, referencia):
    if tuple(e["competencia"] for e in entradas) != COMPETENCIAS:
        raise ValueError("A simulação exige a publicação homologada de janeiro a setembro de 2026.")
    auditadas = referencia["arquivos"]
    for entrada in entradas:
        auditoria = auditadas[entrada["competencia"]]
        if (entrada["status"] != "processado" or entrada["recurso"] != auditoria["recurso_id"]
                or entrada["sha256"] != auditoria["sha256_bruto"]
                or entrada["saida"]["sha256"] != auditoria["sha256_tratado"]):
            raise ValueError("Os recursos ou hashes divergem da referência auditada.")
    return {mes: auditadas[mes]["temporal"]["emissoes_por_dia"] for mes in COMPETENCIAS}


def simular(area, referencia):
    manifesto = ler_json(area.manifesto)
    entradas = manifesto["recursos"]
    distribuicoes = validar_referencia(entradas, referencia)
    totais = validar(area, manifesto)
    precedencia = fonte_por_dia(distribuicoes)
    resumos = {nome: Resumo() for nome in ("A", "B", "C")}
    integrais, precedentes, rastreabilidade, sequencias = {}, {}, {}, {}
    for entrada in entradas:
        mes = entrada["competencia"]
        contagens = integrais[mes] = Counter()
        escolhidas = precedentes[mes] = Counter()
        dias = Counter()
        hash_total, hash_fora = hashlib.sha256(), hashlib.sha256()
        for chave, linha in linhas_da_fonte(area, entrada):
            emissao = linha["data_emissao_cat"]
            diaria = len(emissao) == 10
            if diaria:
                dias[emissao] += 1
            contagens[chave] += 1
            hash_total.update(chave)
            if emissao and emissao[:7] != mes:
                hash_fora.update(chave)
            resumos["A"].observar(mes, linha)
            if mes not in INCLUSAO_INTEGRAL:
                resumos["B"].observar(mes, linha)
            if not diaria or precedencia.get(emissao) == mes:
                escolhidas[chave] += 1
                resumos["C"].observar(mes, linha)
        if dias != distribuicoes[mes] or sum(contagens.values()) != entrada["processados"]:
            raise ValueError(f"Distribuição ou quantidade de registros divergente em {mes}.")
        sequencias[mes] = hash_total.digest(), hash_fora.digest()
        rastreabilidade[mes] = {"recurso_id": entrada["recurso"], "sha256_bruto": entrada["sha256"],
                              "sha256_tratado": entrada["saida"]["sha256"], "registros": entrada["processados"]}

    pares = verificar_inclusao(integrais, [*INCLUSAO_INTEGRAL.items(), ("2026-07", "2026-06")])
    if any(par["registros_sem_cobertura_no_abrangente"] for par in pares):
        raise ValueError("A inclusão integral esperada não foi comprovada para o cenário B.")
    comparacoes = [("2026-05", "2026-06"), ("2026-06", "2026-07")]
    sequencia_confirmada = [{"recurso_nominal": origem, "restante_fora_do_mes_iguala_ao_recurso_nominal": outro,
                            "igual": sequencias[origem][1] == sequencias[outro][0]} for origem, outro in comparacoes]
    maximo_por_recurso = Counter()
    for contagens in integrais.values():
        maximo_por_recurso |= contagens
    selecionados = {"A": integrais, "B": {k: v for k, v in integrais.items() if k not in INCLUSAO_INTEGRAL},
                     "C": precedentes}
    cenarios = {}
    for nome, resumo in resumos.items():
        cenarios[nome] = resumo.resultado()
        if cenarios[nome]["registros"] != sum(sum(c.values()) for c in selecionados[nome].values()):
            raise ValueError(f"Contagem do cenário {nome} não reconciliada.")
        cenarios[nome]["repeticoes"] = estatisticas_repeticao(selecionados[nome], maximo_por_recurso)
    if cenarios["A"]["registros"] != totais["processados"]:
        raise ValueError("O cenário A não reconcilia com a publicação ativa.")
    cruzamentos = [{"recursos_nominais": [a, b], "fingerprints_compartilhados": len(x.keys() & y.keys())}
                    for (a, x), (b, y) in combinations(integrais.items(), 2)]
    return {"schema_version": 1, "status": "simulacao_sem_adocao", "contrato": manifesto["assinatura"]["contrato"],
            "versao_regras": manifesto["assinatura"]["versao_regras"], "recursos": rastreabilidade,
            "inclusoes_por_multiplicidade": pares, "sequencia_fora_do_mes": sequencia_confirmada,
            "sobreposicoes_entre_recursos": cruzamentos, "precedencia_por_dia_cenario_c": precedencia,
            "colunas_projecao_estimativa": COLUNAS_PROJECAO, "cenarios": cenarios}


def validar_saida(caminho, raiz):
    caminho = caminho.absolute()
    permitidos = {raiz / "data/qualidade/cat/simulacao-cenarios-2026.json",
                  raiz / "docs/dados/cenarios-cat-2026.json"}
    if caminho not in permitidos or caminho.resolve() != caminho:
        raise ValueError("Escolha a saída operacional ou documental autorizada para a simulação.")
    for parte in (caminho, *caminho.parents):
        if parte == raiz:
            break
        if parte == caminho and not parte.exists() and not parte.is_symlink():
            continue
        info = parte.lstat()
        esperado = stat.S_ISREG if parte == caminho else stat.S_ISDIR
        if not esperado(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("A saída da simulação exige arquivo e diretórios locais regulares.")
    return caminho


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--saida", type=Path, help="Grava somente o relatório agregado de simulação em JSON.")
    args = cli.parse_args()
    try:
        if args.saida:
            validar_saida(args.saida, RAIZ)
        evidencia = ler_json(RAIZ / "docs/dados/qualidade-cat-2026.json")
        resultado = simular(Area(RAIZ / "data"), evidencia)
        if args.saida:
            gravar_json(validar_saida(args.saida, RAIZ), resultado)
        else:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, csv.Error) as erro:
        print(f"Simulação bloqueada: {erro}", file=sys.stderr)
        return 1
    return 0
