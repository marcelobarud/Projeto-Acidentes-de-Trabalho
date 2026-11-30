"""Investiga datas e repetições exatas sem publicar registros ou fingerprints."""

from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from itertools import combinations


@lru_cache(maxsize=4096)
def diferenca_dias(ocorrencia, emissao):
    return (date.fromisoformat(emissao) - date.fromisoformat(ocorrencia)).days


class AuditoriaTemporal:
    def __init__(self, competencia):
        self.competencia = competencia
        self.ocorrencias = Counter()
        self.emissoes = Counter()
        self.estados = defaultdict(Counter)
        self.intervalos = Counter()
        self.contagens = Counter(ocorrencias_anteriores_ao_mes_nominal=0, ocorrencias_posteriores_ao_mes_nominal=0)

    def observar(self, tratada):
        ocorrencia = tratada["data_acidente"]
        emissao = tratada["data_emissao_cat"]
        self.estados["ocorrencia"][tratada["status_data_ocorrencia"]] += 1
        self.estados["emissao"][tratada["status_data_emissao"]] += 1
        if ocorrencia:
            self.ocorrencias[ocorrencia[:7]] += 1
            self.contagens["ocorrencias_anteriores_ao_mes_nominal"] += ocorrencia[:7] < self.competencia
            self.contagens["ocorrencias_posteriores_ao_mes_nominal"] += ocorrencia[:7] > self.competencia
            self._limites("ocorrencia", ocorrencia)
        if emissao:
            if len(emissao) == 10:
                self.emissoes[emissao] += 1
            self._limites("emissao", emissao)
        if len(ocorrencia) == len(emissao) == 10:
            self.intervalos[diferenca_dias(ocorrencia, emissao)] += 1
        return ocorrencia[:7], emissao[:7]

    def _limites(self, eixo, valor):
        precisao = "dia" if len(valor) == 10 else "mes"
        minimo, maximo = f"{eixo}_minimo_{precisao}", f"{eixo}_maximo_{precisao}"
        self.contagens[minimo] = min(self.contagens.get(minimo, valor), valor)
        self.contagens[maximo] = max(self.contagens.get(maximo, valor), valor)

    def resultado(self):
        bins = Counter()
        for atraso, n in self.intervalos.items():
            if atraso < 0:
                faixa = "antes_do_acidente"
            elif atraso == 0:
                faixa = "mesmo_dia"
            elif atraso <= 7:
                faixa = "1_a_7_dias"
            elif atraso <= 30:
                faixa = "8_a_30_dias"
            elif atraso <= 90:
                faixa = "31_a_90_dias"
            else:
                faixa = "mais_de_90_dias"
            bins[faixa] += n
        comparaveis = sum(self.intervalos.values())
        return {**self.contagens, "estados_datas": self.estados,
                "ocorrencias_por_mes": dict(sorted(self.ocorrencias.items())),
                "emissoes_por_dia": dict(sorted(self.emissoes.items())),
                "comparaveis_em_dias": comparaveis,
                "emissoes_antes_do_acidente": bins["antes_do_acidente"],
                "emissoes_depois_do_acidente": comparaveis - bins["antes_do_acidente"] - bins["mesmo_dia"],
                "intervalos_dias": dict(sorted(self.intervalos.items())), "faixas_intervalo": bins}


def sobreposicoes(particoes, datas):
    """Conta cada fingerprint uma vez no resumo global e uma vez em cada par em que aparece."""
    frequencias = Counter()
    presencas = Counter()
    internos = {}
    for competencia, contagens in particoes.items():
        repetidos = [n for n in contagens.values() if n > 1]
        internos[competencia] = {"fingerprints_repetidos": len(repetidos), "linhas_envolvidas": sum(repetidos),
                                 "excedentes": sum(n - 1 for n in repetidos)}
        frequencias.update(contagens)
        presencas.update(contagens.keys())

    pares = []
    por_janela, cruzados = Counter(), Counter()
    por_meses = {"ocorrencia": defaultdict(Counter), "emissao": defaultdict(Counter)}
    for chave, n in frequencias.items():
        if n <= 1:
            continue
        por_janela.update(fingerprints_repetidos=1, linhas_envolvidas=n, excedentes=n - 1)
        varias_competencias = presencas[chave] > 1
        if varias_competencias:
            cruzados.update(fingerprints_compartilhados=1, linhas_envolvidas=n, excedentes=n - 1)
        for eixo, mes in zip(por_meses, datas[chave], strict=True):
            por_meses[eixo][mes or "sem_mes"].update(linhas_envolvidas=n, excedentes=n - 1,
                                                     linhas_em_varias_competencias=n if varias_competencias else 0)

    for (mes_a, a), (mes_b, b) in combinations(particoes.items(), 2):
        comuns = a.keys() & b.keys()
        emissoes = Counter()
        ocorrencias = Counter()
        for chave in comuns:
            ocorrencia, emissao = datas[chave]
            ocorrencias[ocorrencia or "sem_mes"] += 1
            emissoes[emissao or "sem_mes"] += 1
        pares.append({"competencias": [mes_a, mes_b], "fingerprints_compartilhados": len(comuns),
                      "linhas_envolvidas": sum(a[chave] + b[chave] for chave in comuns),
                      "menor_multiplicidade_somada": sum(min(a[chave], b[chave]) for chave in comuns),
                      "fingerprints_por_mes_de_ocorrencia": dict(sorted(ocorrencias.items())),
                      "fingerprints_por_mes_de_emissao": dict(sorted(emissoes.items()))})
    return {"internas": internos, "janela": por_janela, "entre_competencias": cruzados,
            "excedentes_de_presenca_entre_competencias": por_janela["excedentes"] - sum(
                dados["excedentes"] for dados in internos.values()),
            "pares": pares, "distribuicao_temporal_na_janela": por_meses}
