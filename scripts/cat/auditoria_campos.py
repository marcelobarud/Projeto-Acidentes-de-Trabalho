"""Audita preenchimento e associações agregadas sem guardar valores pessoais."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
import re
import unicodedata


VERSAO_AUDITORIA = "1"
MINIMO_CELULA = 20

_CAMPOS = {
    "data_acidente_competencia": {"posicao": 2, "tipo": "data", "uso": "referência de ocorrência publicada"},
    "cbo_codigo": {"posicao": 3, "tipo": "codigo_cbo", "uso": "ocupação, seis dígitos observados sem conferência em lista oficial"},
    "cbo_descricao": {"posicao": 4, "tipo": "texto", "uso": "descrição da ocupação"},
    "cid10_codigo": {"posicao": 5, "tipo": "bloqueado", "uso": "bloqueado para análise"},
    "cid10_descricao": {"posicao": 6, "tipo": "bloqueado", "uso": "bloqueado para análise"},
    "cnae_codigo": {"posicao": 7, "tipo": "codigo_cnae", "uso": "atividade cadastral, quatro dígitos observados sem conferência em lista oficial"},
    "cnae_descricao": {"posicao": 8, "tipo": "texto", "uso": "atividade cadastral do empregador"},
    "emitente_cat": {"posicao": 9, "tipo": "texto", "uso": "categoria publicada"},
    "especie_beneficio": {"posicao": 10, "tipo": "texto", "uso": "categoria publicada"},
    "filiacao_segurado": {"posicao": 11, "tipo": "texto", "uso": "categoria publicada"},
    "indicador_obito": {"posicao": 12, "tipo": "sim_nao", "uso": "indicador publicado"},
    "municipio_empregador": {"posicao": 13, "tipo": "codigo_cadastral", "uso": "referência cadastral do empregador"},
    "natureza_lesao": {"posicao": 14, "tipo": "texto", "uso": "categoria publicada"},
    "origem_cadastramento": {"posicao": 15, "tipo": "texto", "uso": "categoria publicada"},
    "agente_causador": {"posicao": 1, "tipo": "texto", "uso": "categoria publicada"},
    "parte_corpo": {"posicao": 16, "tipo": "anatomia", "uso": "classificação anatômica conservadora"},
    "sexo": {"posicao": 17, "tipo": "sexo", "uso": "categoria demográfica"},
    "tipo_acidente": {"posicao": 18, "tipo": "tipo_acidente", "uso": "categoria publicada"},
    "uf_ocorrencia": {"posicao": 19, "tipo": "bloqueado", "uso": "bloqueado para análise geográfica"},
    "uf_empregador": {"posicao": 20, "tipo": "uf_empregador", "uso": "referência cadastral do empregador"},
    "data_afastamento": {"posicao": 21, "tipo": "data", "uso": "data previdenciária"},
    "data_despacho": {"posicao": 22, "tipo": "data", "uso": "data previdenciária"},
    "data_acidente": {"posicao": 23, "tipo": "data", "uso": "referência principal de ocorrência"},
    "data_nascimento": {"posicao": 24, "tipo": "nascimento", "uso": "somente estado de preenchimento e precisão"},
    "data_emissao": {"posicao": 25, "tipo": "data", "uso": "referência administrativa"},
    "tipo_empregador": {"posicao": 26, "tipo": "tipo_empregador", "uso": "categoria cadastral, sem identificador"},
    "identificador_empregador": {"posicao": 27, "tipo": "sensivel", "uso": "não exportado nem contado por valor"},
    "codigo_parte_corpo": {"posicao": None, "tipo": "inexistente", "uso": "inexistente no leiaute da CAT"},
    "lateralidade": {"posicao": None, "tipo": "inexistente", "uso": "inexistente no leiaute da CAT"},
    "faixa_etaria_na_ocorrencia": {"posicao": None, "tipo": "derivado", "uso": "faixa derivada sem exportar a data de nascimento"},
}

_AUSENTES = {"-", "{n class}", "{ñ class}", "em branco", "nao informado", "nao informada",
             "ignorado", "zerado", "0000/00", "000000", "00/00/0000", "0000-00-00", "0000"}
_UFS = {"acre", "alagoas", "amapa", "amazonas", "bahia", "ceara", "distrito federal", "espirito santo",
        "goias", "maranhao", "mato grosso", "mato grosso do sul", "minas gerais", "para", "paraiba", "parana",
        "pernambuco", "piaui", "rio de janeiro", "rio grande do norte", "rio grande do sul", "rondonia", "roraima",
        "santa catarina", "sao paulo", "sergipe", "tocantins"}
_TIPOS = {"tipico", "trajeto", "doenca"}
_SIM_NAO = {"sim", "nao"}
_TIPO_EMPREGADOR = {"cnpj/cgc", "cpf", "nit", "ignorado"}


def _dobrar(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", valor.casefold())
    return "".join(char for char in texto if not unicodedata.combining(char))


def _data(valor: str) -> tuple[str, str]:
    texto = " ".join(valor.split())
    if not texto:
        return "vazio", "ausente"
    dobrado = _dobrar(texto)
    if dobrado in _AUSENTES:
        return "marcador_ausencia", "ausente"
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            datetime.strptime(texto, formato)
            return "preenchido_valido", "dia"
        except ValueError:
            pass
    for formato in ("%Y/%m", "%Y-%m", "%Y%m"):
        try:
            datetime.strptime(texto, formato)
            return "preenchido_valido", "mes"
        except ValueError:
            pass
    return "invalido", "invalida"


def _classificar(valor: str, tipo: str, nascimento: tuple[str, str] | None = None) -> str:
    if tipo == "inexistente":
        return "inexistente"
    texto = " ".join(valor.split())
    if not texto:
        return "vazio"
    dobrado = _dobrar(texto)
    if tipo == "nascimento":
        return (nascimento or _data(texto))[0]
    if tipo == "derivado":
        return "preenchido_valido" if texto in {"0–17", "18–29", "30–39", "40–49", "50–59", "60+"} else "vazio"
    if dobrado in _AUSENTES or (tipo == "codigo_cnae" and dobrado == "0000"):
        return "marcador_ausencia"
    if tipo == "sensivel":
        return "presente_sem_contar_valor"
    if tipo == "data":
        return _data(texto)[0]
    if tipo == "bloqueado":
        return "presente_bloqueado"
    if tipo == "sexo":
        if dobrado in {"masculino", "feminino"}:
            return "preenchido_valido"
        if dobrado in {"nao informado", "indeterminado"}:
            return "marcador_ausencia"
        return "desconhecido"
    if tipo == "tipo_acidente":
        if dobrado in _TIPOS:
            return "preenchido_valido"
        return "desconhecido"
    if tipo == "sim_nao":
        return "preenchido_valido" if dobrado in _SIM_NAO else "desconhecido"
    if tipo == "uf_empregador":
        if dobrado == "zerado":
            return "marcador_ausencia"
        return "preenchido_valido" if dobrado in _UFS else "desconhecido"
    if tipo == "tipo_empregador":
        return "preenchido_valido" if dobrado in _TIPO_EMPREGADOR else "desconhecido"
    if tipo == "codigo_cnae":
        if re.fullmatch(r"\d{4}", texto):
            return "preenchido_valido"
        if re.fullmatch(r"\d{1,4}", texto):
            return "invalido"
        return "desconhecido"
    if tipo == "codigo_cbo":
        if re.fullmatch(r"\d{6}", texto):
            return "preenchido_valido"
        if re.fullmatch(r"\d{1,5}", texto):
            return "invalido"
        return "desconhecido"
    if tipo == "codigo_cadastral":
        return "preenchido_sem_validacao"
    if tipo == "anatomia":
        return "preenchido_sem_validacao"
    return "preenchido_sem_validacao"


@lru_cache(maxsize=8192)
def _classificar_categoria(valor: str, tipo: str) -> str:
    return _classificar(valor, tipo)


def _somar_tabela(origem: Counter, limite: int) -> dict:
    total = sum(origem.values())
    valores = {rotulo: quantidade for rotulo, quantidade in sorted(origem.items()) if quantidade >= limite}
    suprimidos = total - sum(valores.values())
    if suprimidos:
        valores["suprimido_por_privacidade"] = suprimidos
    return {rotulo: {"registros": quantidade, "percentual": round(100 * quantidade / total, 2) if total else 0.0}
            for rotulo, quantidade in valores.items()}


class AuditoriaCampos:
    """Acumula uma competência e retorna apenas contagens agregadas e protegidas."""

    def __init__(self, competencia: str, *, minimo_celula: int = MINIMO_CELULA):
        if minimo_celula < 1:
            raise ValueError("O limite mínimo para publicação deve ser pelo menos 1.")
        self.competencia = competencia
        self.minimo_celula = minimo_celula
        self.lidos = 0
        self.estados = {nome: Counter() for nome in _CAMPOS}
        self.associacoes: dict[str, Counter] = defaultdict(Counter)
        self.precisao_nascimento = Counter()

    def observar(self, bruta: list[str], tratada: dict) -> None:
        """Recebe uma linha original posicional e sua linha tratada, sem armazená-las."""
        if len(bruta) != 27:
            raise ValueError("Linha bruta incompatível com o leiaute de 27 colunas.")
        if not isinstance(tratada, dict):
            raise ValueError("Linha tratada precisa ser um mapeamento de campos.")
        self.lidos += 1
        nascimento = _data(bruta[23])
        estado_por_campo: dict[str, str] = {}
        for nome, campo in _CAMPOS.items():
            if campo["tipo"] == "derivado":
                valor = str(tratada.get(nome, "") or "")
            else:
                valor = bruta[campo["posicao"] - 1] if campo["posicao"] is not None else ""
            tipo = campo["tipo"]
            if tipo == "nascimento":
                status = nascimento[0]
            elif tipo == "sensivel":
                status = _classificar(valor, tipo)
            else:
                status = _classificar_categoria(valor, tipo)
            estado_por_campo[nome] = status
            self.estados[nome][status] += 1

        _, precisao = nascimento
        self.precisao_nascimento[precisao] += 1

        sexo_presente = estado_por_campo["sexo"] == "preenchido_valido"
        nascimento_diario = estado_por_campo["data_nascimento"] == "preenchido_valido" and nascimento[1] == "dia"
        conjunto = "ambos_preenchidos" if sexo_presente and nascimento_diario else (
            "ambos_sem_dado_util" if not sexo_presente and not nascimento_diario else
            "sexo_sem_dado_util" if not sexo_presente else "nascimento_sem_data_diaria"
        )
        self.associacoes["demografia_conjunta"][conjunto] += 1
        self.associacoes["sexo_por_nascimento"][f"{estado_por_campo['sexo']}|{estado_por_campo['data_nascimento']}"] += 1

        faixa_bruta = tratada.get("faixa_etaria_na_ocorrencia", "") or ""
        faixa = faixa_bruta if faixa_bruta in {"0–17", "18–29", "30–39", "40–49", "50–59", "60+"} else "sem_faixa_etaria"
        tipo_bruto = _dobrar(str(tratada.get("tipo_acidente_original", "")))
        tipo = tipo_bruto if tipo_bruto in _TIPOS else "outro_ou_sem_tipo"
        mes_emissao = _mes(tratada.get("data_emissao_cat"))
        mes_ocorrencia = _mes(tratada.get("data_acidente"))
        status_demo = conjunto
        for eixo, valor in (("tipo", tipo), ("mes_emissao", mes_emissao), ("mes_ocorrencia", mes_ocorrencia),
                            ("faixa_etaria", faixa)):
            self.associacoes[f"demografia_por_{eixo}"][f"{valor}|{status_demo}"] += 1

        cnae = bruta[6].strip()
        grupo_cnae = cnae[:2] if re.fullmatch(r"\d{4}", cnae) and cnae != "0000" else "sem_codigo_util"
        cbo = bruta[2].strip()
        grupo_cbo = cbo[0] if re.fullmatch(r"\d{6}", cbo) and cbo != "000000" else "sem_codigo_util"
        self.associacoes["demografia_por_divisao_cnae"][f"{grupo_cnae}|{status_demo}"] += 1
        self.associacoes["demografia_por_grande_grupo_cbo"][f"{grupo_cbo}|{status_demo}"] += 1

    def resultado(self) -> dict:
        campos = {}
        for nome, definicao in _CAMPOS.items():
            contagens = self.estados[nome]
            if not contagens:
                contagens = Counter({"inexistente": self.lidos})
            publicados = {rotulo: quantidade for rotulo, quantidade in sorted(contagens.items())
                          if quantidade >= self.minimo_celula}
            suprimidos = sum(contagens.values()) - sum(publicados.values())
            if suprimidos:
                publicados["suprimido_por_privacidade"] = suprimidos
            campos[nome] = {
                "posicao_origem": definicao["posicao"],
                "uso_analitico": definicao["uso"],
                "registros": self.lidos,
                "preenchidos": sum(quantidade for estado, quantidade in contagens.items()
                                   if estado not in {"vazio", "marcador_ausencia", "inexistente"}),
                "percentual_preenchimento": round(
                    100 * sum(quantidade for estado, quantidade in contagens.items()
                              if estado not in {"vazio", "marcador_ausencia", "inexistente"}) / self.lidos, 2
                ) if self.lidos else 0.0,
                "validos_no_dominio_observado": contagens.get("preenchido_valido", 0),
                "estados": {estado: {"registros": quantidade,
                                     "percentual": round(100 * quantidade / self.lidos, 2) if self.lidos else 0.0}
                            for estado, quantidade in publicados.items()},
            }
        associacoes = {}
        for nome, contagens in sorted(self.associacoes.items()):
            if nome == "demografia_conjunta":
                if any(quantidade < self.minimo_celula for quantidade in contagens.values()):
                    associacoes[nome] = {"distribuicao_suprimida": True}
                else:
                    associacoes[nome] = {"categorias": _somar_tabela(contagens, self.minimo_celula)}
                continue
            partes: dict[str, Counter] = {}
            suprimidos_por_dimensao = Counter()
            dimensoes = set()
            for chave, quantidade in contagens.items():
                if "|" in chave:
                    dimensao, grupo = chave.split("|", 1)
                else:
                    dimensao, grupo = "total", chave
                dimensoes.add(dimensao)
                if quantidade < self.minimo_celula:
                    suprimidos_por_dimensao[dimensao] += quantidade
                else:
                    partes.setdefault(dimensao, Counter())[grupo] += quantidade
            associacoes[nome] = {}
            for dimensao in sorted(dimensoes):
                if suprimidos_por_dimensao[dimensao]:
                    associacoes[nome][dimensao] = {"distribuicao_suprimida": True}
                else:
                    associacoes[nome][dimensao] = {"grupos": _somar_tabela(partes[dimensao], self.minimo_celula)}
        precisao_publicada = {rotulo: quantidade for rotulo, quantidade in self.precisao_nascimento.items()
                              if quantidade >= self.minimo_celula}
        total_precisao_suprimido = sum(self.precisao_nascimento.values()) - sum(precisao_publicada.values())
        precisao_publicada = {
            rotulo: {"registros": quantidade,
                     "percentual": round(100 * quantidade / self.lidos, 2) if self.lidos else 0.0}
            for rotulo, quantidade in precisao_publicada.items()
        }
        if total_precisao_suprimido:
            precisao_publicada["suprimido_por_privacidade"] = {
                "registros": total_precisao_suprimido,
                "percentual": round(100 * total_precisao_suprimido / self.lidos, 2) if self.lidos else 0.0,
            }
        return {
            "competencia_nominal": self.competencia,
            "registros_observados": self.lidos,
            "limite_minimo_celula": self.minimo_celula,
            "campos": campos,
            "associacoes_demograficas": associacoes,
            "precisao_data_nascimento": precisao_publicada,
            "privacidade": {
                "valores_de_data_nascimento_lidos_somente_em_memoria": True,
                "datas_e_identificadores_individuais_exportados": False,
                "uf_ocorrencia": "bloqueada_para_analise_geografica",
                "geografia_empregador": "referencia_cadastral_apenas",
                "cid10": "bloqueado_para_analise",
            },
            "versao_auditoria": VERSAO_AUDITORIA,
        }


def _mes(valor) -> str:
    texto = str(valor or "")
    if re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", texto):
        return texto[:7]
    return "data_ausente_ou_invalida"
