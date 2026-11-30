import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.cat.pipeline import digest, gravar_json
from scripts.cat import publicacao_dimensional as dimensional
from scripts.cat.publicacao_analitica import CAMPOS_ANALITICOS, POLITICA


class PublicacaoDimensionalTest(unittest.TestCase):
    def setUp(self):
        area = self.enterContext(TemporaryDirectory())
        self.raiz = Path(area)
        self.plana = self.raiz / "data/analitica/cat"
        self.snapshot = self.plana / "snapshot-plano"
        self.snapshot.mkdir(parents=True)
        self.base = self.raiz / "data/analitica/cat-dimensional"
        self.arquivo = self.snapshot / "CAT-2026-01.csv"
        self.enterContext(patch.object(dimensional, "validar_publicacao"))
        self.registro = {
            **dict.fromkeys(CAMPOS_ANALITICOS, ""),
            "recurso_id": "fixture", "competencia_nominal": "2026-01",
            "data_acidente": "2026-01-01", "data_emissao_cat": "2026-01-02",
            "cbo_codigo": "000000", "parte_corpo_original": "Mão", "grupo_anatomico": "Maos",
            "status_mapeamento_anatomico": "exato", "regiao_visualizavel": "sim",
        }
        self.gravar_fonte()

    def gravar_fonte(self, *, identidade="origem", linhas=None):
        linhas = linhas or [self.registro, self.registro, {
            **self.registro, "regiao_visualizavel": "nao", "cbo_codigo": "",
            "status_mapeamento_anatomico": "ausente", "data_acidente": "2026-10-01",
        }]
        with self.arquivo.open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.DictWriter(stream, fieldnames=CAMPOS_ANALITICOS, delimiter=";")
            escritor.writeheader()
            for i, linha in enumerate(linhas, 1):
                escritor.writerow({**linha, "posicao_linha_origem": i})
        visual = sum(linha["regiao_visualizavel"] == "sim" for linha in linhas)
        gravar_json(self.plana / "manifesto.json", {
            "politica": POLITICA, "diretorio_csv": self.snapshot.name, "versao_regras_origem": "fixture",
            "identidade_publicacao": identidade, "registros": len(linhas),
            "elegiveis_silhueta": visual, "fora_da_silhueta": len(linhas) - visual,
            "recursos": [{"competencia_nominal": "2026-01", "recurso_id": "fixture", "registros": len(linhas)}],
            "arquivos": [{"nome": self.arquivo.name, "registros": len(linhas), "sha256": digest(self.arquivo)}],
        })

    def csv(self, pasta, tabela):
        with (pasta / f"{tabela}.csv").open(encoding="utf-8", newline="") as stream:
            leitor = csv.DictReader(stream, delimiter=";")
            self.assertEqual(leitor.fieldnames, list(dimensional.SCHEMAS[tabela]))
            return list(leitor)

    def test_materializa_multiplicidade_chaves_e_desconhecidos(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        fato = self.csv(pasta, "FatoCAT")
        self.assertEqual(len(fato), 3)
        self.assertEqual(fato[0], fato[1])
        self.assertEqual({l["Chave"] for l in self.csv(pasta, "DimCBO")}, {"000000", dimensional.AUSENTE})
        self.assertEqual(self.csv(pasta, "DimCNAE")[0]["SituacaoCodigo"], "Ausente")
        self.assertEqual(fato[0]["chave_anatomica"], str(dimensional._registro_anatomia(self.registro)[0]))
        self.assertEqual(manifesto["limites_temporais"]["data_acidente"], ["2026-01-01", "2026-10-01"])
        self.assertEqual(manifesto["integridade"], {"chaves_orfas": 0, "chaves_duplicadas": 0})
        self.assertEqual(manifesto["elegiveis_silhueta"], 2)
        self.assertEqual(dimensional.publicar(self.raiz), (pasta, manifesto))
        self.assertEqual((pasta / "manifesto.json").read_bytes(), (self.base / "manifesto.json").read_bytes())

    def test_chaves_estaveis_e_ponteiro_publicado_depois_do_snapshot(self):
        anterior, _ = dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        bytes_anteriores = ponteiro.read_bytes()
        antiga_chave = self.csv(anterior, "FatoCAT")[0]["chave_anatomica"]
        self.gravar_fonte(identidade="nova", linhas=[self.registro, {**self.registro, "cbo_codigo": "012345"}])

        def falhar_ponteiro(caminho, dados):
            if caminho == ponteiro:
                raise OSError("Falha simulada antes de ativar o snapshot")
            gravar_json(caminho, dados)

        with patch.object(dimensional, "gravar_json", side_effect=falhar_ponteiro):
            with self.assertRaises(OSError):
                dimensional.publicar(self.raiz)
        self.assertEqual(ponteiro.read_bytes(), bytes_anteriores)
        novo, manifesto = dimensional.publicar(self.raiz)
        self.assertNotEqual(novo, anterior)
        self.assertTrue(anterior.exists())
        self.assertEqual(json.loads(ponteiro.read_bytes())["snapshot"], novo.name)
        self.assertEqual(self.csv(novo, "FatoCAT")[0]["chave_anatomica"], antiga_chave)
        self.assertEqual(manifesto["registros"], 2)

    def test_rejeita_hash_alterado_e_chave_orfa_com_hash_atualizado(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        caminho = pasta / "FatoCAT.csv"
        linhas = self.csv(pasta, "FatoCAT")
        linhas[0]["cbo_key"] = "orfao"
        with caminho.open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.DictWriter(stream, fieldnames=dimensional.SCHEMAS["FatoCAT"], delimiter=";")
            escritor.writeheader()
            escritor.writerows(linhas)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            dimensional.validar_snapshot(pasta, manifesto)
        manifesto["tabelas"]["FatoCAT"].update(sha256=digest(caminho), bytes=caminho.stat().st_size)
        with self.assertRaisesRegex(ValueError, "órfã"):
            dimensional.validar_snapshot(pasta, manifesto)

    def test_rejeita_colisao_preservando_ponteiro(self):
        dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        anterior = ponteiro.read_bytes()
        self.gravar_fonte(identidade="nova")
        original = dimensional._registro_anatomia

        def forcar_colisao(registro):
            return (1, *original(registro)[1:])

        with patch.object(dimensional, "_registro_anatomia", side_effect=forcar_colisao):
            with self.assertRaisesRegex(ValueError, "Colisão"):
                dimensional.publicar(self.raiz)
        self.assertEqual(ponteiro.read_bytes(), anterior)

    def test_rejeita_arquivo_extra_e_schema_reordenado(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        extra = pasta / "outra-publicacao.csv"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "fora do contrato"):
            dimensional.validar_snapshot(pasta, manifesto)
        extra.unlink()
        caminho = pasta / "DimCBO.csv"
        texto = caminho.read_text(encoding="utf-8").replace("Chave;Rotulo", "Rotulo;Chave", 1)
        caminho.write_text(texto, encoding="utf-8")
        manifesto["tabelas"]["DimCBO"].update(sha256=digest(caminho), bytes=caminho.stat().st_size)
        with self.assertRaisesRegex(ValueError, "Esquema"):
            dimensional.validar_snapshot(pasta, manifesto)
