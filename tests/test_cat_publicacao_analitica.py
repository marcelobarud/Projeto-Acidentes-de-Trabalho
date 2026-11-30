"""Testes locais da projeção analítica B, sem acessar microdados reais."""

import csv
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.cat import publicacao_analitica as publicacao
from scripts.cat.transformacao import CAMPOS_SAIDA


class PublicacaoAnaliticaTests(unittest.TestCase):
    def test_projeta_campos_analiticos_e_preserva_parte_corpo_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp) / "origem.csv", Path(tmp) / "CAT-2026-01.csv"
            linha = {campo: "" for campo in CAMPOS_SAIDA}
            linha.update(recurso_id="recurso-1", posicao_linha_origem="2", competencia_nominal="2026-01",
                         parte_corpo_original="Cabeça, NIC", grupo_anatomico="Cabeca")
            with origem.open("w", encoding="utf-8", newline="") as stream:
                escritor = csv.DictWriter(stream, fieldnames=CAMPOS_SAIDA, delimiter=";", lineterminator="\n")
                escritor.writeheader()
                escritor.writerow(linha)

            sha, registros = publicacao._projetar(origem, destino, 1)

            self.assertEqual(registros, 1)
            self.assertEqual(sha, hashlib.sha256(destino.read_bytes()).hexdigest())
            with destino.open(encoding="utf-8", newline="") as stream:
                leitor = csv.DictReader(stream, delimiter=";")
                self.assertEqual(leitor.fieldnames, list(publicacao.CAMPOS_ANALITICOS))
                projetada = next(leitor)
            self.assertEqual(projetada["parte_corpo_original"], "Cabeça, NIC")
            self.assertNotIn("chave_linha_tecnica", projetada)
            self.assertNotIn("data_nascimento", projetada)

    def test_bloqueia_contagem_divergente_na_origem(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp) / "origem.csv", Path(tmp) / "saida.csv"
            with origem.open("w", encoding="utf-8", newline="") as stream:
                escritor = csv.DictWriter(stream, fieldnames=CAMPOS_SAIDA, delimiter=";")
                escritor.writeheader()
                escritor.writerow({campo: "" for campo in CAMPOS_SAIDA})
            with self.assertRaisesRegex(ValueError, "Contagem divergente"):
                publicacao._projetar(origem, destino, 2)

    def test_validador_confere_hash_contrato_e_total_do_diretorio(self):
        from unittest.mock import patch

        with (tempfile.TemporaryDirectory() as tmp, patch.object(publicacao, "CONTAGENS_B", {"2026-01": 1}),
              patch.object(publicacao, "ELEGIVEIS_B", 1)):
            raiz = Path(tmp)
            pasta = raiz / "data/analitica/cat/ativa"
            pasta.mkdir(parents=True)
            arquivo = pasta / "CAT-2026-01.csv"
            with arquivo.open("w", encoding="utf-8", newline="") as stream:
                escritor = csv.DictWriter(stream, fieldnames=publicacao.CAMPOS_ANALITICOS, delimiter=";",
                                          lineterminator="\n")
                escritor.writeheader()
                escritor.writerow({campo: "sim" if campo == "regiao_visualizavel" else ""
                                    for campo in publicacao.CAMPOS_ANALITICOS})
            manifesto = {"cenario": "B", "politica": publicacao.POLITICA,
                         "colunas": list(publicacao.CAMPOS_ANALITICOS), "diretorio_csv": "ativa", "registros": 1,
                         "recursos": [{"competencia_nominal": "2026-01", "registros": 1}],
                         "elegiveis_silhueta": 1, "fora_da_silhueta": 0,
                         "arquivos": [{"nome": arquivo.name, "sha256": hashlib.sha256(arquivo.read_bytes()).hexdigest(),
                                       "registros": 1}]}
            manifesto_path = raiz / "data/analitica/cat/manifesto.json"
            manifesto_path.write_text("{}", encoding="utf-8")
            valido = publicacao.validar_publicacao(raiz, manifesto)
            self.assertEqual(valido["arquivos"], 1)
            self.assertEqual(valido["registros"], 1)
            with self.assertRaisesRegex(ValueError, "contagens homologados"):
                publicacao.validar_publicacao(raiz, {**manifesto, "arquivos": [], "registros": 0})
            arquivo.write_text("corrompido", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                publicacao.validar_publicacao(raiz, manifesto)

    def test_bloqueia_estudo_de_outra_versao(self):
        manifesto = {"assinatura": {"contrato": "contrato-a", "versao_regras": "v1"}, "recursos": []}
        estudo = {"schema_version": 1, "contrato": "contrato-b", "versao_regras": "v1"}
        with self.assertRaisesRegex(ValueError, "Contrato do estudo"):
            publicacao._validar_evidencias(manifesto, estudo)


if __name__ == "__main__":
    unittest.main()
