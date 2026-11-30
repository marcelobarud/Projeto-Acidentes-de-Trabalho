"""Materializa a estrela da CAT sem alterar a composição da publicação plana."""

from __future__ import annotations

from collections import Counter
import csv
from datetime import date
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import tempfile

from .pipeline import Area, bloqueio, digest, gravar_json, ler_json
from .publicacao_analitica import CAMPOS_ANALITICOS, POLITICA, _verificar_caminho_local, validar_publicacao


CONTRATO = "cat-dimensional-v2"
AUSENTE = "§AUSENTE§"
FATO = "FatoCAT"
ANATOMIA = "DimAnatomia"
RECURSO = "DimRecurso"
SIMPLES = {
    "DimTipoAcidente": ("tipo_acidente_key", "tipo_acidente_original"),
    "DimCNAE": ("cnae_key", "cnae_codigo"),
    "DimCBO": ("cbo_key", "cbo_codigo"),
    "DimSexo": ("sexo_key", "sexo_original"),
    "DimFaixaEtaria": ("faixa_etaria_key", "faixa_etaria_na_ocorrencia"),
    "DimNaturezaLesao": ("natureza_lesao_key", "natureza_lesao_original"),
    "DimAgenteCausador": ("agente_causador_key", "agente_causador_original"),
}
CAMPOS_ANATOMIA = (
    "parte_corpo_original", "grupo_anatomico", "subregiao_anatomica",
    "status_mapeamento_anatomico", "regiao_visualizavel",
)
SCHEMAS = {
    FATO: ("data_acidente", "data_emissao_cat", "indicador_obito_acidente", "arquivo_origem",
           "chave_anatomica", *(chave for chave, _ in SIMPLES.values())),
    ANATOMIA: ("Chave", *CAMPOS_ANATOMIA, "CategoriaExclusao", "OrdemAnatomica"),
    RECURSO: ("arquivo_origem", "recurso_id", "competencia_nominal", "sha256_arquivo", "registros_manifesto"),
    **{nome: ("Chave", "Rotulo", atributo, *(("SituacaoCodigo",) if nome in {"DimCNAE", "DimCBO"} else ()))
       for nome, (_, atributo) in SIMPLES.items()},
}
ORDEM = ("Cabeca", "Pescoco", "Ombros", "Bracos", "Maos", "Sistemas", "Tronco", "TroncoGeral", "Dorso",
         "Quadris", "Superiores", "Inferiores", "Pernas", "Joelhos", "Pes", "Multiplas", "SemLocal")
EXCLUSOES = {
    "partes_multiplas": "Partes múltiplas", "sistema_aparelho": "Sistemas e aparelhos",
    "lesao_sem_localizacao": "Lesão sem localização", "regiao_ampla": "Região ampla", "ausente": "Ausente",
    "sem_correspondencia": "Sem correspondência", "categoria_generica": "Categoria genérica", "ambiguo": "Ambíguo",
}
REFERENCIAS = {RECURSO: 3, ANATOMIA: 4, **{nome: i for i, nome in enumerate(SIMPLES, 5)}}


def _arquivo(pasta, nome):
    return pasta / f"{nome}.csv"


def _identidade(origem_sha):
    return hashlib.sha256(f"{CONTRATO}\n{origem_sha}".encode()).hexdigest()


def _chave_textual(valor):
    if valor == AUSENTE:
        raise ValueError("Valor publicado coincide com a chave reservada de ausência.")
    return valor if valor.strip() else AUSENTE


def _registro_dimensao(nome, valor):
    chave = _chave_textual(valor)
    linha = (chave, "Sem informação" if chave == AUSENTE else valor, "" if chave == AUSENTE else valor)
    if nome in {"DimCNAE", "DimCBO"}:
        estado = "Ausente" if chave == AUSENTE else "Informado"
        if nome == "DimCBO":
            estado = f"Código {estado.lower()}"
            if chave == "000000":
                linha = (chave, "000000 · marcador de ausência", valor)
                estado = "Marcador 000000"
        linha += (estado,)
    return linha


def _registro_anatomia(registro):
    atributos = tuple(registro[campo] for campo in CAMPOS_ANATOMIA)
    return _classificar_anatomia(atributos)


@lru_cache(maxsize=256)
def _classificar_anatomia(atributos):
    _, grupo, _, status, visualizavel = atributos
    if visualizavel not in {"sim", "nao"}:
        raise ValueError("Elegibilidade anatômica inválida.")
    natural = json.dumps(atributos, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    chave = int.from_bytes(hashlib.sha256(natural).digest()[:4], "big")
    categoria = "Representável na silhueta" if visualizavel == "sim" else EXCLUSOES.get(status, "Status desconhecido")
    ordem = ORDEM.index(grupo) + 1 if grupo in ORDEM else 999
    return chave, *atributos, categoria, ordem


def _ler_csv(stream, colunas):
    linhas = csv.reader(stream, delimiter=";", strict=True)
    if next(linhas, None) != list(colunas):
        raise ValueError("Esquema CSV divergente.")
    for linha in linhas:
        if len(linha) != len(colunas):
            raise ValueError("Largura CSV divergente.")
        yield linha


def _materializar(pasta, origem, manifesto):
    dimensoes = {nome: {} for nome in REFERENCIAS}
    recursos = {r["competencia_nominal"]: r for r in manifesto["recursos"]}
    limites = {campo: [None, None] for campo in SCHEMAS[FATO][:2]}
    contagens = Counter()
    total = 0
    with _arquivo(pasta, FATO).open("w", encoding="utf-8", newline="") as stream:
        fato = csv.writer(stream, delimiter=";", lineterminator="\r\n")
        fato.writerow(SCHEMAS[FATO])
        for item in manifesto["arquivos"]:
            nome = item["nome"]
            competencia = nome.removeprefix("CAT-").removesuffix(".csv")
            recurso = recursos[competencia]
            dimensoes[RECURSO][nome] = (nome, recurso["recurso_id"], competencia, item["sha256"], item["registros"])
            with (origem / nome).open(encoding="utf-8", newline="") as entrada:
                for linha in _ler_csv(entrada, CAMPOS_ANALITICOS):
                    registro = dict(zip(CAMPOS_ANALITICOS, linha))
                    if (registro["competencia_nominal"], registro["recurso_id"]) != (competencia, recurso["recurso_id"]):
                        raise ValueError("Linha com recurso de origem divergente.")
                    for campo, intervalo in limites.items():
                        valor = registro[campo]
                        if valor:
                            if date.fromisoformat(valor).isoformat() != valor:
                                raise ValueError("Data fora do formato ISO.")
                            intervalo[0] = min(intervalo[0] or valor, valor)
                            intervalo[1] = max(intervalo[1] or valor, valor)
                    anatomia = _registro_anatomia(registro)
                    anterior = dimensoes[ANATOMIA].setdefault(anatomia[0], anatomia)
                    if anterior != anatomia:
                        raise ValueError("Colisão de chave substituta em DimAnatomia.")
                    chaves = []
                    for tabela, (_, atributo) in SIMPLES.items():
                        valor = registro[atributo]
                        chave = _chave_textual(valor)
                        if chave not in dimensoes[tabela]:
                            dimensoes[tabela][chave] = _registro_dimensao(tabela, valor)
                        chaves.append(chave)
                    fato.writerow([*(registro[c] for c in SCHEMAS[FATO][:3]), nome, anatomia[0], *chaves])
                    contagens[registro["regiao_visualizavel"]] += 1
                    total += 1
    if (total, contagens["sim"], contagens["nao"]) != (
        manifesto["registros"], manifesto["elegiveis_silhueta"], manifesto["fora_da_silhueta"]
    ):
        raise ValueError("As contagens materializadas divergem da publicação plana.")
    linhas = {FATO: total}
    for nome, registros in dimensoes.items():
        with _arquivo(pasta, nome).open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.writer(stream, delimiter=";", lineterminator="\r\n")
            escritor.writerow(SCHEMAS[nome])
            escritor.writerows(registros[chave] for chave in sorted(registros))
        linhas[nome] = len(registros)
    return linhas, limites


def validar_snapshot(pasta, manifesto):
    """Confere arquivos físicos, unicidade, chaves órfãs e contagens publicadas."""
    tabelas = manifesto["tabelas"]
    if (manifesto["contrato"] != CONTRATO or manifesto["politica"] != POLITICA
            or set(tabelas) != set(SCHEMAS)
            or {p.name for p in pasta.iterdir()} != {"manifesto.json", *(f"{n}.csv" for n in SCHEMAS)}):
        raise ValueError("Snapshot dimensional fora do contrato.")
    chaves = {}
    elegibilidade = {}
    contagens = Counter()
    limites = {campo: [None, None] for campo in SCHEMAS[FATO][:2]}
    for nome in (*REFERENCIAS, FATO):
        caminho = _verificar_caminho_local(_arquivo(pasta, nome), pasta, "file")
        metadados = tabelas[nome]
        if (metadados["colunas"] != list(SCHEMAS[nome]) or metadados["bytes"] != caminho.stat().st_size
                or metadados["sha256"] != digest(caminho)):
            raise ValueError(f"Metadados ou SHA-256 divergentes em {nome}.")
        contagem = 0
        with caminho.open(encoding="utf-8", newline="") as stream:
            linhas = _ler_csv(stream, SCHEMAS[nome])
            if nome == FATO:
                for linha in linhas:
                    for dimensao, coluna in REFERENCIAS.items():
                        if linha[coluna] not in chaves[dimensao]:
                            raise ValueError(f"Chave órfã para {dimensao}.")
                    for campo, valor in zip(limites, linha[:2]):
                        if valor:
                            intervalo = limites[campo]
                            intervalo[0] = min(intervalo[0] or valor, valor)
                            intervalo[1] = max(intervalo[1] or valor, valor)
                    contagens[elegibilidade[linha[REFERENCIAS[ANATOMIA]]]] += 1
                    contagem += 1
            else:
                conjunto = set()
                chaves[nome] = conjunto
                equivalentes = set()
                for linha in linhas:
                    chave = linha[0]
                    equivalente = chave.casefold()
                    if not chave or equivalente in equivalentes:
                        raise ValueError(f"Chave ausente ou duplicada em {nome}.")
                    conjunto.add(chave)
                    equivalentes.add(equivalente)
                    if nome == ANATOMIA:
                        elegibilidade[chave] = linha[5]
                    contagem += 1
        if contagem != metadados["linhas"]:
            raise ValueError(f"Contagem dimensional divergente em {nome}.")
    if tabelas[FATO]["linhas"] != manifesto["registros"]:
        raise ValueError("Quantidade de registros da fato diverge do manifesto.")
    if (contagens["sim"] != manifesto["elegiveis_silhueta"]
            or contagens["nao"] != manifesto["fora_da_silhueta"]
            or set(contagens) - {"sim", "nao"} or limites != manifesto["limites_temporais"]
            or manifesto["integridade"] != {"chaves_orfas": 0, "chaves_duplicadas": 0}):
        raise ValueError("Elegibilidade, limites temporais ou integridade divergentes.")


def publicar(raiz: Path):
    raiz = raiz.resolve()
    area = Area(raiz / "data")
    base = _verificar_caminho_local(raiz / "data/analitica/cat-dimensional", raiz, "dir")
    plana = raiz / "data/analitica/cat"
    ponteiro_plano = _verificar_caminho_local(plana / "manifesto.json", raiz, "file")
    base.mkdir(parents=True, exist_ok=True)
    ponteiro = _verificar_caminho_local(base / "manifesto.json", base, "file")
    with bloqueio(area):
        origem_sha = digest(ponteiro_plano)
        fonte = ler_json(ponteiro_plano)
        identidade = _identidade(origem_sha)
        destino = _verificar_caminho_local(base / f"snapshot-{identidade[:24]}", base, "dir")
        if destino.exists():
            manifesto = ler_json(_verificar_caminho_local(destino / "manifesto.json", destino, "file"))
            if (manifesto["identidade_publicacao"] != identidade or manifesto["snapshot"] != destino.name
                    or manifesto["origem"]["sha256"] != origem_sha
                    or manifesto["origem"]["identidade"] != fonte["identidade_publicacao"]
                    or manifesto["recursos"] != fonte["recursos"]
                    or any(manifesto[c] != fonte[c] for c in ("registros", "elegiveis_silhueta", "fora_da_silhueta"))):
                raise ValueError("Identidade dimensional incompatível com a origem.")
            validar_snapshot(destino, manifesto)
        else:
            validar_publicacao(raiz, fonte)
            with tempfile.TemporaryDirectory(prefix=".preparacao-", dir=base) as temp:
                pasta = Path(temp)
                origem = plana / fonte["diretorio_csv"]
                linhas, limites = _materializar(pasta, origem, fonte)
                if any(digest(origem / item["nome"]) != item["sha256"] for item in fonte["arquivos"]):
                    raise ValueError("CSV plano mudou durante a materialização.")
                manifesto = {
                    "contrato": CONTRATO, "versao_regras": CONTRATO, "politica": POLITICA,
                    "identidade_publicacao": identidade, "snapshot": destino.name,
                    "origem": {"sha256": origem_sha, "identidade": fonte["identidade_publicacao"],
                               "versao_regras": fonte["versao_regras_origem"]},
                    "recursos": fonte["recursos"],
                    **{c: fonte[c] for c in ("registros", "elegiveis_silhueta", "fora_da_silhueta")},
                    "limites_temporais": limites,
                    "integridade": {"chaves_orfas": 0, "chaves_duplicadas": 0},
                    "tabelas": {nome: {"colunas": list(SCHEMAS[nome]), "linhas": n,
                                       "bytes": _arquivo(pasta, nome).stat().st_size,
                                       "sha256": digest(_arquivo(pasta, nome))}
                                for nome, n in linhas.items()},
                }
                gravar_json(pasta / "manifesto.json", manifesto)
                validar_snapshot(pasta, manifesto)
                pasta.rename(destino)
        if digest(ponteiro_plano) != origem_sha:
            raise ValueError("Ponteiro plano mudou durante a publicação dimensional.")
        if not ponteiro.exists() or ler_json(ponteiro) != manifesto:
            gravar_json(ponteiro, manifesto)
        return destino, manifesto
