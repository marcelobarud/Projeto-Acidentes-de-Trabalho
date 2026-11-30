"""Publicação local do cenário B da CAT para consumo restrito no Power BI."""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import stat
import tempfile

from .pipeline import Area, bloqueio, digest, gravar_json, ler_json, validar
from .transformacao import CAMPOS_SAIDA


POLITICA = "B-2026-v1"
SELECAO_EXCLUIDA = {"2026-06", "2026-07"}
CONTAGENS_B = {"2026-01": 53595, "2026-02": 65622, "2026-03": 72021, "2026-04": 74363,
               "2026-05": 214049, "2026-08": 67583, "2026-09": 77619}
ELEGIVEIS_B = 525070
CAMPOS_ANALITICOS = (
    "recurso_id", "posicao_linha_origem", "competencia_nominal", "data_acidente", "data_emissao_cat",
    "tipo_acidente_original", "grupo_anatomico", "subregiao_anatomica", "status_mapeamento_anatomico",
    "regiao_visualizavel", "sexo_original", "faixa_etaria_na_ocorrencia", "cnae_codigo", "cbo_codigo",
    "natureza_lesao_original", "agente_causador_original", "indicador_obito_acidente", "parte_corpo_original",
)


def _validar_evidencias(manifesto_integral, estudo):
    if estudo.get("schema_version") != 1:
        raise ValueError("Versão do estudo de cenários não suportada.")
    if estudo.get("contrato") != manifesto_integral["assinatura"]["contrato"]:
        raise ValueError("Contrato do estudo diverge da publicação integral ativa.")
    if estudo.get("versao_regras") != manifesto_integral["assinatura"]["versao_regras"]:
        raise ValueError("Versão das regras no estudo diverge da publicação integral ativa.")

    fontes = {entrada["competencia"]: entrada for entrada in manifesto_integral["recursos"]
              if entrada.get("status") == "processado"}
    auditoria = estudo["recursos"]
    if set(fontes) != set(auditoria):
        raise ValueError("O conjunto de recursos do estudo diverge da publicação integral.")

    selecionadas = []
    for competencia, referencia in auditoria.items():
        entrada = fontes[competencia]
        if (entrada["recurso"] != referencia["recurso_id"]
                or entrada["sha256"] != referencia["sha256_bruto"]
                or entrada["saida"]["sha256"] != referencia["sha256_tratado"]
                or entrada["processados"] != referencia["registros"]):
            raise ValueError(f"Recurso, hash ou contagem divergente do estudo em {competencia}.")
        if competencia not in SELECAO_EXCLUIDA:
            selecionadas.append((competencia, entrada, referencia))

    cenario = estudo["cenarios"]["B"]
    contagens = cenario["registros_por_recurso_nominal"]
    if {mes: ref["registros"] for mes, _, ref in selecionadas} != contagens:
        raise ValueError("Seleção do cenário B não reconcilia com as contagens por recurso do estudo.")
    if sum(contagens.values()) != cenario["registros"]:
        raise ValueError("Total do cenário B não reconcilia com as contagens por recurso.")
    if tuple(estudo["colunas_projecao_estimativa"]) != tuple(
            campo for campo in CAMPOS_ANALITICOS if campo != "parte_corpo_original"):
        raise ValueError("Projeção documentada diverge do contrato analítico de 17 colunas.")
    if contagens != CONTAGENS_B:
        raise ValueError("A versão de B-2026-v1 não apresenta a contagem homologada de 624.852.")
    return selecionadas, cenario


def _projetar(arquivo_origem, destino, contagem_esperada, sha_esperado=None):
    if sha_esperado is not None and digest(arquivo_origem) != sha_esperado:
        raise ValueError(f"Hash de origem divergente antes da leitura de {arquivo_origem.name}.")
    sha = hashlib.sha256()
    registros = 0
    with arquivo_origem.open("r", encoding="utf-8", newline="") as origem, \
            destino.open("w", encoding="utf-8", newline="") as saida:
        leitor = csv.DictReader(origem, delimiter=";", strict=True)
        if leitor.fieldnames != list(CAMPOS_SAIDA):
            raise ValueError(f"Contrato tratado divergente em {arquivo_origem.name}.")
        escritor = csv.DictWriter(saida, fieldnames=CAMPOS_ANALITICOS, delimiter=";", lineterminator="\n",
                                  extrasaction="raise")
        escritor.writeheader()
        for linha in leitor:
            if None in linha or any(linha[campo] is None for campo in CAMPOS_ANALITICOS):
                raise ValueError(f"Largura inválida em {arquivo_origem.name}, linha {registros + 2}.")
            escritor.writerow({campo: linha[campo] for campo in CAMPOS_ANALITICOS})
            registros += 1
        if registros != contagem_esperada:
            raise ValueError(f"Contagem divergente em {arquivo_origem.name}: {registros} != {contagem_esperada}.")
    with destino.open("rb") as stream:
        for bloco in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(bloco)
    if sha_esperado is not None and digest(arquivo_origem) != sha_esperado:
        raise ValueError(f"Hash de origem alterado durante a leitura de {arquivo_origem.name}.")
    return sha.hexdigest(), registros


def _verificar_caminho_local(caminho: Path, limite: Path, tipo_final: str | None = None):
    """Rejeita links e reparse points usando o caminho lexical antes de resolver."""
    caminho, limite = caminho.absolute(), limite.absolute()
    if not caminho.is_relative_to(limite):
        raise ValueError("Caminho fora da área local autorizada.")
    atual = limite
    partes = caminho.relative_to(limite).parts
    if any(parte in {".", ".."} for parte in partes):
        raise ValueError("Caminho lexical com travessia de diretório bloqueado.")
    candidatos = [atual]
    for parte in partes:
        atual = atual / parte
        candidatos.append(atual)
    for indice, candidato in enumerate(candidatos):
        if not candidato.exists() and not candidato.is_symlink():
            continue
        info = candidato.lstat()
        atributos = getattr(info, "st_file_attributes", 0)
        if stat.S_ISLNK(info.st_mode) or atributos & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
            raise ValueError("Link simbólico ou reparse point bloqueado na área de publicação.")
        final = indice == len(candidatos) - 1
        if not final and not stat.S_ISDIR(info.st_mode):
            raise ValueError("Componente intermediário não é diretório local regular.")
        if final and tipo_final == "file" and not stat.S_ISREG(info.st_mode):
            raise ValueError("Arquivo referenciado não é arquivo regular local.")
        if final and tipo_final == "dir" and not stat.S_ISDIR(info.st_mode):
            raise ValueError("Diretório referenciado não é diretório local regular.")
    return caminho


def publicar(raiz: Path, estudo_path: Path | None = None) -> dict:
    raiz = raiz.resolve()
    area = Area(raiz / "data")
    saida_raiz = raiz / "data/analitica/cat"
    _verificar_caminho_local(saida_raiz, raiz, "dir")
    saida_raiz.mkdir(parents=True, exist_ok=True)
    _verificar_caminho_local(saida_raiz, raiz, "dir")
    estudo_path = (estudo_path or raiz / "docs/dados/cenarios-cat-2026.json").absolute()
    with bloqueio(area):
        manifesto_sha_inicial = digest(area.manifesto)
        manifesto_integral = ler_json(area.manifesto)
        totais = validar(area, manifesto_integral)
        estudo_sha_inicial = digest(estudo_path)
        estudo = ler_json(estudo_path)
        selecionadas, cenario = _validar_evidencias(manifesto_integral, estudo)

        identidade_dados = {
            "politica": POLITICA,
            "manifesto_integral_sha256": manifesto_sha_inicial,
            "estudo_sha256": estudo_sha_inicial,
            "contrato": estudo["contrato"],
            "versao_regras": estudo["versao_regras"],
            "recursos": [{"competencia": mes, "recurso": entrada["recurso"],
                          "sha256_bruto": entrada["sha256"], "sha256_tratado": entrada["saida"]["sha256"],
                          "registros": referencia["registros"]}
                         for mes, entrada, referencia in selecionadas],
        }
        identidade = hashlib.sha256(json.dumps(identidade_dados, sort_keys=True, ensure_ascii=False,
                                               separators=(",", ":")).encode("utf-8")).hexdigest()
        diretorio_relativo = f"snapshot-{identidade[:24]}"
        destino_final = saida_raiz / diretorio_relativo
        manifesto_path = saida_raiz / "manifesto.json"

        if manifesto_path.exists() or manifesto_path.is_symlink():
            _verificar_caminho_local(manifesto_path, saida_raiz, "file")
        if manifesto_path.is_file():
            ativo = ler_json(manifesto_path)
            if ativo.get("identidade_publicacao") == identidade:
                recursos_ativos = [{"competencia_nominal": item["competencia"], "recurso_id": item["recurso"],
                                    "sha256_bruto": item["sha256_bruto"], "sha256_tratado": item["sha256_tratado"],
                                    "registros": item["registros"]} for item in identidade_dados["recursos"]]
                if (ativo.get("referencia_integral", {}).get("sha256") != manifesto_sha_inicial
                        or ativo.get("referencia_estudo", {}).get("sha256") != estudo_sha_inicial
                        or ativo.get("recursos") != recursos_ativos):
                    raise ValueError("Ponteiro ativo não reconcilia com a identidade do snapshot.")
                validar_publicacao(raiz, ativo)
                if (digest(area.manifesto) != manifesto_sha_inicial or digest(estudo_path) != estudo_sha_inicial):
                    raise ValueError("Manifesto integral ou estudo mudou durante a validação do snapshot ativo.")
                return ativo

        if destino_final.exists() or destino_final.is_symlink():
            raise ValueError("O diretório do snapshot já existe sem ser o ponteiro ativo; preservado para revisão.")

        recursos, arquivos = [], []
        with tempfile.TemporaryDirectory(prefix=".preparacao-", dir=saida_raiz) as temporario:
            pasta = Path(temporario)
            for competencia, entrada, referencia in selecionadas:
                relativo = entrada["saida"]["caminho"]
                origem_lexical = area.dados / relativo
                if not origem_lexical.is_relative_to(area.tratados):
                    raise ValueError("CSV tratado fora da área de publicação integral.")
                origem = _verificar_caminho_local(origem_lexical, area.dados, "file")
                if entrada["saida"].get("bytes") is not None and origem.stat().st_size != entrada["saida"]["bytes"]:
                    raise ValueError(f"Tamanho do CSV tratado diverge em {competencia}.")
                nome = f"CAT-{competencia}.csv"
                sha, registros = _projetar(origem, pasta / nome, referencia["registros"],
                                           sha_esperado=referencia["sha256_tratado"])
                arquivos.append({"nome": nome, "sha256": sha, "registros": registros})
                recursos.append({"competencia_nominal": competencia, "recurso_id": entrada["recurso"],
                                 "sha256_bruto": entrada["sha256"], "sha256_tratado": entrada["saida"]["sha256"],
                                 "registros": registros})

            if sum(item["registros"] for item in arquivos) != cenario["registros"]:
                raise ValueError("Contagem final da publicação analítica diverge do cenário B.")
            if (digest(area.manifesto) != manifesto_sha_inicial or digest(estudo_path) != estudo_sha_inicial):
                raise ValueError("Manifesto integral ou estudo mudou durante a geração do snapshot.")

            manifesto = {
                "versao_manifesto": 1,
                "publicado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "status": "publicada_local",
                "cenario": "B",
                "politica": POLITICA,
                "identidade_publicacao": identidade,
                "contrato_origem": estudo["contrato"],
                "versao_regras_origem": estudo["versao_regras"],
                "diretorio_csv": diretorio_relativo,
                "referencia_integral": {"manifesto": "../../qualidade/cat/manifesto.json",
                                         "sha256": manifesto_sha_inicial, "registros_integral": totais["processados"]},
                "referencia_estudo": {"caminho": "../../../docs/dados/cenarios-cat-2026.json",
                                      "sha256": estudo_sha_inicial},
                "registros": cenario["registros"],
                "elegiveis_silhueta": cenario["elegiveis_silhueta"],
                "fora_da_silhueta": cenario["fora_da_silhueta"],
                "colunas": list(CAMPOS_ANALITICOS),
                "recursos": recursos,
                "arquivos": arquivos,
            }
            validar_publicacao(raiz, manifesto, diretorio_override=pasta, caminho_manifesto=manifesto_path)
            if (digest(area.manifesto) != manifesto_sha_inicial or digest(estudo_path) != estudo_sha_inicial):
                raise ValueError("Manifesto integral ou estudo mudou após validação da staging.")
            pasta.rename(destino_final)
            validar_publicacao(raiz, manifesto, caminho_manifesto=None)
            if (digest(area.manifesto) != manifesto_sha_inicial or digest(estudo_path) != estudo_sha_inicial):
                raise ValueError("Manifesto integral ou estudo mudou antes da troca do ponteiro analítico.")
            gravar_json(manifesto_path, manifesto)
        return manifesto


def validar_publicacao(raiz: Path, manifesto: dict | None = None, *, diretorio_override: Path | None = None,
                       caminho_manifesto: Path | None = None) -> dict:
    raiz = raiz.resolve()
    base = raiz / "data/analitica/cat"
    manifesto = manifesto or ler_json(base / "manifesto.json")
    if manifesto.get("politica") != POLITICA or manifesto.get("cenario") != "B":
        raise ValueError("Manifesto não corresponde à política aprovada B-2026-v1.")
    if manifesto.get("colunas") != list(CAMPOS_ANALITICOS):
        raise ValueError("Manifesto tem projeção de campos divergente.")
    recursos = manifesto.get("recursos", [])
    arquivos = manifesto.get("arquivos", [])
    if (len(recursos) != len(CONTAGENS_B) or len(arquivos) != len(CONTAGENS_B)
            or {r["competencia_nominal"]: r["registros"] for r in recursos} != CONTAGENS_B
            or {a["nome"]: a["registros"] for a in arquivos} != {f"CAT-{mes}.csv": n for mes, n in CONTAGENS_B.items()}
            or manifesto.get("registros") != sum(CONTAGENS_B.values())):
        raise ValueError("Manifesto não reconcilia os recursos, arquivos e contagens homologados.")
    diretorio_referenciado = diretorio_override or (base / manifesto["diretorio_csv"])
    _verificar_caminho_local(diretorio_referenciado, base, "dir")
    diretorio = diretorio_referenciado.resolve(strict=True)
    if not diretorio.is_relative_to(base.resolve()) or diretorio == base.resolve():
        raise ValueError("Diretório CSV fora da área analítica permitida.")
    esperados = set()
    nomes = set()
    total = 0
    elegiveis = 0
    posicao_visual = CAMPOS_ANALITICOS.index("regiao_visualizavel")
    for arquivo in arquivos:
        referenciado = diretorio / arquivo["nome"]
        _verificar_caminho_local(referenciado, diretorio, "file")
        caminho = referenciado.resolve(strict=True)
        if caminho.parent != diretorio or caminho in esperados:
            raise ValueError("Arquivo CSV fora do diretório publicado ou link simbólico detectado.")
        nomes.add(arquivo["nome"])
        if digest(caminho) != arquivo["sha256"]:
            raise ValueError(f"SHA-256 divergente em {arquivo['nome']}.")
        with caminho.open(encoding="utf-8", newline="") as stream:
            leitor = csv.reader(stream, delimiter=";", strict=True)
            if next(leitor, None) != list(CAMPOS_ANALITICOS):
                raise ValueError(f"Cabeçalho divergente em {arquivo['nome']}.")
            contagem = 0
            for linha in leitor:
                if len(linha) != len(CAMPOS_ANALITICOS):
                    raise ValueError(f"Largura divergente em {arquivo['nome']}.")
                if linha[posicao_visual] not in ("sim", "nao"):
                    raise ValueError(f"Elegibilidade inválida em {arquivo['nome']}.")
                elegiveis += linha[posicao_visual] == "sim"
                contagem += 1
        if contagem != arquivo["registros"]:
            raise ValueError(f"Contagem divergente em {arquivo['nome']}.")
        esperados.add(caminho)
        total += contagem
    if len(nomes) != len(manifesto["arquivos"]) or set(diretorio.iterdir()) != esperados or total != manifesto["registros"]:
        raise ValueError("Diretório ou contagem total da publicação diverge do manifesto.")
    if (elegiveis != ELEGIVEIS_B or manifesto.get("elegiveis_silhueta") != elegiveis
            or manifesto.get("fora_da_silhueta") != total - elegiveis):
        raise ValueError("Elegibilidade da publicação diverge da referência homologada e do manifesto.")
    manifesto_hash_path = caminho_manifesto if caminho_manifesto is not None else base / "manifesto.json"
    manifesto_hash = digest(manifesto_hash_path) if manifesto_hash_path and manifesto_hash_path.is_file() else None
    return {"arquivos": len(esperados), "registros": total, "sha256_manifesto": manifesto_hash}
