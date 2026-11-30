"""Consolida classificações anatômicas sem guardar registros ou valores raros."""

from __future__ import annotations

from collections import Counter, defaultdict
import unicodedata


LIMIAR_DIVULGACAO = 10
_STATUS_RECONHECIDOS = frozenset({
    "correspondencia_inequivoca", "regiao_ampla", "partes_multiplas",
    "sistema_aparelho", "lesao_sem_localizacao", "ausente", "sem_correspondencia",
})
_STATUS_CLASSIFICADOS = frozenset({"correspondencia_inequivoca", "regiao_ampla"})
_GRUPOS_CONHECIDOS = frozenset({
    "Cabeca", "Bracos", "Pescoco", "Maos", "Ombros", "Tronco", "TroncoGeral", "Dorso", "Quadris",
    "Pernas", "Joelhos", "Pes", "Superiores", "Inferiores", "Multiplas", "Sistemas", "SemLocal",
})
_CAMPOS_POR_TIPO = {
    "tipico": "tipico",
    "trajeto": "trajeto",
    "doenca": "doenca",
}


def _fold(valor: str) -> str:
    base = unicodedata.normalize("NFKD", valor.casefold())
    return "".join(char for char in base if not unicodedata.combining(char))


class AuditoriaAnatomica:
    """Acumula tabelas de contingência e categorias com supressão de baixa frequência.

    ``observar`` recebe a linha posicional original do CSV (27 colunas) e o
    dicionário correspondente à mesma linha tratada. Os valores de origem ficam
    somente nas contagens em memória e não são incluídos no resultado para
    rótulos desconhecidos ou abaixo do limiar de divulgação.
    """

    def __init__(self, limiar_divulgacao: int = LIMIAR_DIVULGACAO) -> None:
        if limiar_divulgacao < 2:
            raise ValueError("O limiar de divulgação precisa ser de pelo menos dois registros.")
        self._limiar = limiar_divulgacao
        self._por_competencia: dict[str, dict] = {}

    def _contadores(self, competencia: str) -> dict:
        if competencia in self._por_competencia:
            return self._por_competencia[competencia]
        dados = {
            "registros": 0,
            "status": Counter(),
            "elegibilidade": Counter(),
            "status_elegibilidade": Counter(),
            "status_elegibilidade_grupo": Counter(),
            "tipos": Counter(),
            "tipo_status_elegibilidade_grupo": Counter(),
            "rotulos": Counter(),
        }
        self._por_competencia[competencia] = dados
        return dados

    def observar(self, bruta: list[str], tratada: dict) -> None:
        if len(bruta) != 27:
            raise ValueError("A linha original precisa conter 27 campos posicionais.")
        competencia = str(tratada.get("competencia_nominal", ""))
        if not competencia:
            raise ValueError("A linha tratada precisa informar a competência nominal.")

        estado = str(tratada.get("status_mapeamento_anatomico", ""))
        if estado not in _STATUS_RECONHECIDOS:
            estado = "status_desconhecido"
        visivel = str(tratada.get("regiao_visualizavel", "")).casefold() == "sim"
        elegibilidade = "elegivel" if visivel else "fora_da_silhueta"
        grupo_publicado = str(tratada.get("grupo_anatomico", "")).strip()
        grupo = grupo_publicado if grupo_publicado in _GRUPOS_CONHECIDOS else "grupo_ausente_ou_desconhecido"
        tipo_publicado = str(tratada.get("tipo_acidente_original", "")).strip()
        tipo = _CAMPOS_POR_TIPO.get(_fold(tipo_publicado), "tipo_desconhecido_ou_ausente")
        rotulo = " ".join(bruta[15].split())

        dados = self._contadores(competencia)
        dados["registros"] += 1
        dados["status"][estado] += 1
        dados["elegibilidade"][elegibilidade] += 1
        dados["status_elegibilidade"][(estado, elegibilidade)] += 1
        dados["status_elegibilidade_grupo"][(estado, elegibilidade, grupo)] += 1
        dados["tipos"][tipo] += 1
        dados["tipo_status_elegibilidade_grupo"][(tipo, estado, elegibilidade, grupo)] += 1
        if rotulo:
            dados["rotulos"][(rotulo, _fold(rotulo), estado)] += 1

    @staticmethod
    def _linhas(counter: Counter, nomes: tuple[str, ...]) -> list[dict]:
        return [dict(zip(nomes, chave, strict=True), registros=quantidade)
                for chave, quantidade in sorted(counter.items())]

    def _rotulos(self, contadores: Counter) -> dict:
        publicados = []
        suprimidos_registros = 0
        suprimidos_distintos = 0
        for (rotulo, _, estado), quantidade in sorted(contadores.items()):
            if estado == "sem_correspondencia" or estado == "status_desconhecido" or quantidade < self._limiar:
                suprimidos_registros += quantidade
                suprimidos_distintos += 1
                continue
            publicados.append({"rotulo": rotulo, "status": estado, "registros": quantidade})
        return {
            "limiar_divulgacao": self._limiar,
            "rotulos_divulgados": publicados,
            "rotulos_suprimidos": suprimidos_distintos,
            "registros_em_rotulos_suprimidos": suprimidos_registros,
        }

    def _resultado_competencia(self, competencia: str, dados: dict) -> dict:
        classificados = sum(dados["status"].get(status, 0) for status in _STATUS_CLASSIFICADOS)
        visiveis = dados["elegibilidade"].get("elegivel", 0)
        classificados_fora = sum(
            quantidade
            for (status, elegibilidade), quantidade in dados["status_elegibilidade"].items()
            if status in _STATUS_CLASSIFICADOS and elegibilidade == "fora_da_silhueta"
        )
        return {
            "registros": dados["registros"],
            "classificacao_por_status": dict(sorted(dados["status"].items())),
            "elegibilidade_visual": dict(sorted(dados["elegibilidade"].items())),
            "status_por_elegibilidade": self._linhas(
                dados["status_elegibilidade"], ("status", "elegibilidade")),
            "status_elegibilidade_e_grupo": self._linhas(
                dados["status_elegibilidade_grupo"], ("status", "elegibilidade", "grupo")),
            "tipo_status_elegibilidade_e_grupo": self._linhas(
                dados["tipo_status_elegibilidade_grupo"],
                ("tipo_acidente", "status", "elegibilidade", "grupo")),
            "rotulos": self._rotulos(dados["rotulos"]),
            "reconciliacao_visual": {
                "classificados_inequivocos_ou_regiao_ampla": classificados,
                "elegiveis_para_silhueta": visiveis,
                "classificados_fora_da_silhueta": classificados_fora,
            },
        }

    def resultado(self) -> dict:
        competencias = {mes: self._resultado_competencia(mes, dados)
                        for mes, dados in sorted(self._por_competencia.items())}
        agregado = self._contadores_agregados()
        total = self._resultado_competencia("janela", agregado)
        return {"competencias": competencias, "janela": total}

    def _contadores_agregados(self) -> dict:
        agregados = {
            "registros": 0,
            "status": Counter(),
            "elegibilidade": Counter(),
            "status_elegibilidade": Counter(),
            "status_elegibilidade_grupo": Counter(),
            "tipos": Counter(),
            "tipo_status_elegibilidade_grupo": Counter(),
            "rotulos": Counter(),
        }
        for dados in self._por_competencia.values():
            agregados["registros"] += dados["registros"]
            for nome in ("status", "elegibilidade", "status_elegibilidade",
                         "status_elegibilidade_grupo", "tipos", "tipo_status_elegibilidade_grupo", "rotulos"):
                agregados[nome].update(dados[nome])
        return agregados
