"""Publicação local e auditoria do pipeline CAT."""

from collections import Counter
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from uuid import uuid4

from .ingestao import ingestir
from .transformacao import CAMPOS_SAIDA, CONTRATO, VERSAO_REGRAS, processar


VERSAO_MANIFESTO = 1


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(caminho):
    with caminho.open("rb") as arquivo:
        return hashlib.file_digest(arquivo, "sha256").hexdigest()


def gravar_json(caminho, dados):
    with tempfile.NamedTemporaryFile(dir=caminho.parent, suffix=".tmp", delete=False) as arquivo:
        temporario = Path(arquivo.name)
    try:
        temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporario.replace(caminho)
    finally:
        temporario.unlink(missing_ok=True)


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


class Area:
    def __init__(self, dados):
        self.dados = dados.resolve()
        self.brutos = self.dados / "brutos/cat"
        self.tratados = self.dados / "tratados/cat"
        self.qualidade = self.dados / "qualidade/cat"
        self.cache = self.dados / "temporarios/cat"
        self.manifesto = self.qualidade / "manifesto.json"

    def localizar(self, relativo, dentro):
        caminho = (self.dados / relativo).resolve(strict=True)
        if not caminho.is_relative_to(dentro) or caminho == dentro:
            raise ValueError(f"Referência do manifesto fora da área {dentro.name}.")
        return caminho


@contextmanager
def bloqueio(area):
    area.qualidade.mkdir(parents=True, exist_ok=True)
    with (area.qualidade / "pipeline.lock").open("a+b") as arquivo:
        if os.name == "nt":
            import msvcrt

            arquivo.seek(0)
            msvcrt.locking(arquivo.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(arquivo.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def identidade(origem):
    return {campo: origem[campo] for campo in ("catalogo", "recurso", "competencia", "sha256", "coleta_utc")}


def assinatura(origens, referencia):
    return {"contrato": CONTRATO, "versao_regras": VERSAO_REGRAS,
            "referencia_sha256": digest(referencia) if referencia else None,
            "origens": [identidade(origem) for origem in origens]}


def validar_csv(arquivo, contagem, sha256):
    if digest(arquivo) != sha256:
        raise ValueError("SHA-256 do CSV tratado divergente.")
    with arquivo.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter=";", strict=True)
        if next(reader, None) != list(CAMPOS_SAIDA):
            raise ValueError("Cabeçalho do CSV tratado incompatível.")
        linhas = 0
        for row in reader:
            if len(row) != len(CAMPOS_SAIDA):
                raise ValueError(f"Largura incorreta no registro tratado {linhas + 1}.")
            linhas += 1
    if linhas != contagem:
        raise ValueError("Contagem do CSV tratado divergente.")
    return linhas


def validar(area, manifesto):
    if (manifesto["versao_manifesto"] != VERSAO_MANIFESTO or manifesto["assinatura"]["contrato"] != CONTRATO
            or manifesto["assinatura"]["versao_regras"] != VERSAO_REGRAS):
        raise ValueError("Manifesto exige reprocessamento com o contrato ou regras atuais.")
    saida = area.localizar(manifesto["diretorio_csv"], area.tratados)
    relatorio = area.localizar(manifesto["relatorio"]["caminho"], area.qualidade)
    if digest(relatorio) != manifesto["relatorio"]["sha256"]:
        raise ValueError("Relatório de qualidade divergente.")
    totais = ler_json(relatorio)["janela"]
    processados = lidos = 0
    esperados = set()
    fontes = {}
    for entrada in manifesto["recursos"]:
        bruto = area.localizar(entrada["arquivo_bruto"], area.brutos)
        if bruto.stat().st_size != entrada["bytes"] or digest(bruto) != entrada["sha256"]:
            raise ValueError(f"Arquivo bruto alterado ou incompleto na competência {entrada['competencia']}.")
        if entrada["status"] == "hash_ja_contabilizado":
            if entrada["sha256"] not in fontes or entrada["alias_de"] != fontes[entrada["sha256"]]:
                raise ValueError("Alias de conteúdo bruto sem partição correspondente.")
            continue
        if entrada["status"] != "processado" or entrada["sha256"] in fontes:
            raise ValueError("Status ou unicidade do recurso processado inconsistente.")
        fontes[entrada["sha256"]] = entrada["recurso"]
        arquivo = area.localizar(entrada["saida"]["caminho"], saida)
        esperados.add(arquivo)
        processados += validar_csv(arquivo, entrada["processados"], entrada["saida"]["sha256"])
        lidos += entrada["lidos"]
    if (set(saida.iterdir()) != esperados or processados != totais["processados"]
            or lidos != totais["lidos"] or lidos != processados + totais["nao_processados"]):
        raise ValueError("Reconciliação da janela ou composição do diretório CSV divergente.")
    return totais


def preparar_particao(area, origem, destino, forcar):
    chave = json.dumps([CONTRATO, VERSAO_REGRAS, identidade(origem)], sort_keys=True).encode("utf-8")
    chave = hashlib.sha256(chave).hexdigest()
    csv_cache = area.cache / f"{chave}.csv"
    json_cache = area.cache / f"{chave}.json"
    if not forcar and csv_cache.is_file() and json_cache.is_file():
        try:
            registro = ler_json(json_cache)
            qualidade = registro["qualidade"]
            validar_csv(csv_cache, qualidade["processados"], registro["csv_sha256"])
            fingerprints = Counter(registro["fingerprints"])
            if sum(fingerprints.values()) != qualidade["lidos"]:
                raise ValueError("Cache de repetição incompleto.")
        except (OSError, ValueError, KeyError, csv.Error):
            pass
        else:
            shutil.copyfile(csv_cache, destino)
            return qualidade, fingerprints, registro["csv_sha256"], "reaproveitado"

    qualidade, fingerprints = processar(origem, destino)
    sha256 = digest(destino)
    validar_csv(destino, qualidade["processados"], sha256)
    if (qualidade["lidos"] != qualidade["processados"] + qualidade["nao_processados"]
            or sum(fingerprints.values()) != qualidade["lidos"]):
        raise ValueError("A partição não reconciliou os registros de origem.")
    with tempfile.TemporaryDirectory(dir=area.cache) as pasta:
        temporario = Path(pasta) / "particao.csv"
        shutil.copyfile(destino, temporario)
        temporario.replace(csv_cache)
    gravar_json(json_cache, {"qualidade": qualidade, "csv_sha256": sha256,
                           "fingerprints": {k.hex() if isinstance(k, bytes) else k: v for k, v in fingerprints.items()}})
    fingerprints = Counter({k.hex() if isinstance(k, bytes) else k: v for k, v in fingerprints.items()})
    return qualidade, fingerprints, sha256, "processado"


def confronto_referencia(entrada, qualidade, referencias):
    referencia = referencias.get(entrada["recurso"])
    if referencia is None:
        return {"status": "sem_referencia"}
    igual = entrada["sha256"] == referencia["sha256"]
    esperado = referencia["linhas"]
    if igual and esperado != qualidade["lidos"]:
        raise ValueError(f"Contagem incompatível com os mesmos bytes auditados em {entrada['competencia']}.")
    return {"status": "conferido" if igual else "versao_divergente_requer_revisao",
            "sha256_referencia": referencia["sha256"], "lidos_referencia": esperado,
            "diferenca_lidos": qualidade["lidos"] - esperado}


def agregar_indicadores(arquivos):
    agregados = {}
    for arquivo in arquivos:
        for indicador in ("anatomia_visualizavel", "emissao_posterior_a_ocorrencia",
                          "ocorrencias_fora_da_competencia_nominal", "divergencias_data_acidente_p2_p23",
                          "cabecalhos_repetidos"):
            agregados[indicador] = agregados.get(indicador, 0) + arquivo.get(indicador, 0)
        for indicador, valores in arquivo.items():
            if not isinstance(valores, dict) or not valores:
                continue
            if all(type(n) is int for n in valores.values()):
                agregados.setdefault(indicador, Counter()).update(valores)
            elif all(isinstance(subcontagens, dict) and all(type(n) is int for n in subcontagens.values())
                     for subcontagens in valores.values()):
                grupos = agregados.setdefault(indicador, {})
                for grupo, subcontagens in valores.items():
                    grupos.setdefault(grupo, Counter()).update(subcontagens)
    return agregados


def construir(area, origens, anterior, assinatura_atual, referencias, forcar):
    identificador = uuid4().hex
    resultado = area.tratados / identificador
    metadados_revisao = {r["recurso"]: r["sha256"] for r in (anterior or {}).get("recursos", [])}
    recursos, relatorios, repeticoes = [], {}, []
    totais = Counter(lidos=0, processados=0, nao_processados=0, arquivos_brutos_identicos=0,
                     repeticoes_internas_excedentes=0)
    hashes, comparacoes = {}, {}
    parecer = "reconciliado"
    with tempfile.TemporaryDirectory(prefix=".preparacao-", dir=area.cache) as pasta:
        trabalho = Path(pasta) / "csv"
        trabalho.mkdir()
        for origem in origens:
            entrada = {k: v for k, v in origem.items() if k != "caminho"}
            entrada["arquivo_bruto"] = origem["caminho"].relative_to(area.dados).as_posix()
            recursos.append(entrada)
            sha = entrada["sha256"]
            anterior_sha = metadados_revisao.get(entrada["recurso"])
            if anterior_sha is not None and anterior_sha != sha:
                entrada["substitui_sha256"] = anterior_sha
                parecer = "versao_divergente_requer_revisao"
            if sha in hashes:
                entrada.update(status="hash_ja_contabilizado", alias_de=hashes[sha], saida=None,
                               lidos=None, processados=0, nao_processados=0)
                totais["arquivos_brutos_identicos"] += 1
                continue
            hashes[sha] = entrada["recurso"]
            destino = trabalho / f"CAT-{entrada['competencia']}.csv"
            qualidade, fingerprints, csv_sha, modo = preparar_particao(area, origem, destino, forcar)
            entrada.update({k: qualidade[k] for k in ("lidos", "processados", "nao_processados")})
            if entrada["nao_processados"]:
                raise ValueError(f"Partição {entrada['competencia']} contém registros não processados.")
            referencia = confronto_referencia(entrada, qualidade, referencias)
            if referencia["status"] == "versao_divergente_requer_revisao":
                parecer = referencia["status"]
            elif referencia["status"] == "sem_referencia" and parecer == "reconciliado":
                parecer = referencia["status"]
            entrada.update(status="processado", modo_processamento=modo, layout=CONTRATO,
                           chave_relatorio_qualidade=entrada["competencia"],
                           referencia=referencia, saida={"caminho": (resultado / destino.name)
                           .relative_to(area.dados).as_posix(), "sha256": csv_sha, "bytes": destino.stat().st_size})
            relatorios[entrada["competencia"]] = qualidade
            for competencia, anterior_contagem in comparacoes.items():
                comuns = anterior_contagem.keys() & fingerprints.keys()
                repeticoes.append({"competencias": [competencia, entrada["competencia"]],
                                   "linhas_distintas_iguais": len(comuns),
                                   "menor_multiplicidade_somada": sum(min(anterior_contagem[k], fingerprints[k]) for k in comuns)})
            comparacoes[entrada["competencia"]] = fingerprints
            totais.update({k: qualidade[k] for k in ("lidos", "processados", "nao_processados")})
            totais["repeticoes_internas_excedentes"] += sum(n - 1 for n in fingerprints.values())
        relatorio = area.qualidade / f"qualidade-{identificador}.json"
        gravar_json(relatorio, {"janela": dict(totais), "arquivos": relatorios, "sobreposicoes": repeticoes,
                               "indicadores_janela": agregar_indicadores(relatorios.values()),
                               "status_referencia": parecer})
        trabalho.rename(resultado)
        manifesto = {"versao_manifesto": VERSAO_MANIFESTO, "publicado_utc": utc(),
                     "assinatura": assinatura_atual, "status_referencia": parecer,
                     "diretorio_csv": resultado.relative_to(area.dados).as_posix(),
                     "relatorio": {"caminho": relatorio.relative_to(area.dados).as_posix(), "sha256": digest(relatorio)},
                     "recursos": recursos}
        validar(area, manifesto)
        gravar_json(area.manifesto, manifesto)
    return manifesto


def executar(area, inventario, referencia, competencias, *, acao="executar", locais=None, atualizar=False,
             forcar=False):
    competencias = sorted(set(competencias))
    if acao != "validar" and (not competencias or any(
            not re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", mes) for mes in competencias)):
        raise ValueError("Informe competências no formato AAAA-MM.")
    with bloqueio(area):
        anterior = ler_json(area.manifesto) if area.manifesto.is_file() else None
        if acao == "validar":
            if not anterior:
                raise ValueError("Ainda não existe uma janela publicada para validar.")
            return "validado", anterior, validar(area, anterior)

        falha = area.qualidade / "ultima-falha.json"
        etapa = "ingestao"
        try:
            origens = ingestir(inventario, area.brutos, competencias, fontes_locais=locais, atualizar=atualizar,
                               somente_cache=acao == "processar")
            for origem in origens:
                origem["caminho"] = Path(origem["caminho"])
            origens.sort(key=lambda item: (item["competencia"], item["recurso"]))
            if [item["competencia"] for item in origens] != competencias:
                raise ValueError("Seleção de recursos por competência é ambígua ou incompleta.")
            if len({item["recurso"] for item in origens}) != len(origens):
                raise ValueError("Seleção contém mais de uma versão do mesmo recurso.")
            if acao == "ingerir":
                gravar_json(area.qualidade / "ingestao.json", {"recursos": [
                    {**item, "caminho": item["caminho"].relative_to(area.dados).as_posix()} for item in origens]})
                falha.unlink(missing_ok=True)
                return "ingerido", None, {"arquivos": len(origens)}
            etapa = "transformacao_e_publicacao"
            assinatura_atual = assinatura(origens, referencia)
            if not forcar and anterior and anterior["assinatura"] == assinatura_atual:
                try:
                    totais = validar(area, anterior)
                except (ValueError, OSError, csv.Error):
                    pass
                else:
                    falha.unlink(missing_ok=True)
                    return "reaproveitado", anterior, totais
            area.cache.mkdir(parents=True, exist_ok=True)
            area.tratados.mkdir(parents=True, exist_ok=True)
            referencias = {p["resource_id"]: p for p in ler_json(referencia)["perfis"]} if referencia else {}
            manifesto = construir(area, origens, anterior, assinatura_atual, referencias, forcar)
            falha.unlink(missing_ok=True)
            return "publicado", manifesto, ler_json(area.dados / manifesto["relatorio"]["caminho"])["janela"]
        except (ValueError, OSError, csv.Error, KeyError) as erro:
            gravar_json(falha, {"instante_utc": utc(), "competencias": competencias, "etapa": etapa,
                               "tipo": type(erro).__name__, "status": "bloqueado",
                               "erro": str(erro) if isinstance(erro, ValueError) else "Consulte o erro da execução local."})
            raise
