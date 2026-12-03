"""Testes unitários independentes para a validação e o enriquecimento CBO."""

from __future__ import annotations

import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.cat.cbo_enriquecimento import (
    ARQUIVOS,
    ErroReferencia,
    _escrever_candidata,
    _validar_hierarquia,
    carregar_referencia,
    registros_enriquecidos,
    status_codigo,
)


def _tabela(codigo: str, titulo: str) -> dict[str, str]:
    return {codigo: titulo}


class TestesCBO(unittest.TestCase):
    def setUp(self):
        self.tabelas = {
            "grande_grupo": _tabela("3", "Técnicos de nível médio"),
            "subgrupo_principal": _tabela("32", "Técnicos de nível médio das ciências biológicas"),
            "subgrupo": _tabela("322", "Profissionais da saúde"),
            "familia": _tabela("3222", "Técnicos de enfermagem"),
            "ocupacao": _tabela("322205", "Técnico de enfermagem"),
        }

    def test_preserva_zeros_iniciais_e_hierarquia_prefixada(self):
        tabelas = {
            "grande_grupo": _tabela("0", "Forças Armadas"),
            "subgrupo_principal": _tabela("01", "Forças Armadas"),
            "subgrupo": _tabela("010", "Oficiais das Forças Armadas"),
            "familia": _tabela("0101", "Oficiais generais"),
            "ocupacao": _tabela("010105", "Oficial general da aeronáutica"),
        }
        _validar_hierarquia(tabelas)

    def test_rejeita_familia_sem_subgrupo(self):
        tabelas = {**self.tabelas, "familia": _tabela("9999", "Sem pai")}
        with self.assertRaises(ErroReferencia):
            _validar_hierarquia(tabelas)

    def test_estados_separados_sem_aproximacao(self):
        ocupacoes = self.tabelas["ocupacao"]
        self.assertEqual(status_codigo("", ocupacoes), "Ausente")
        self.assertEqual(status_codigo("000000", ocupacoes), "Marcador 000000")
        self.assertEqual(status_codigo("32A205", ocupacoes), "Código inválido")
        self.assertEqual(status_codigo("322206", ocupacoes), "Sem correspondência")
        self.assertEqual(status_codigo("322205", ocupacoes), "Correspondido")

    def test_enriquecimento_preserva_rotulo_e_nao_muda_sem_match(self):
        linhas = [
            {"Chave": "322205", "Rotulo": "Rótulo original", "cbo_codigo": "322205", "SituacaoCodigo": "Código informado"},
            {"Chave": "x", "Rotulo": "Sem informação", "cbo_codigo": "", "SituacaoCodigo": "Código ausente"},
            {"Chave": "000000", "Rotulo": "000000 · marcador de ausência", "cbo_codigo": "000000", "SituacaoCodigo": "Marcador 000000"},
        ]
        enriquecidas = registros_enriquecidos(linhas, self.tabelas)
        self.assertEqual(enriquecidas[0]["Rotulo"], "Rótulo original")
        self.assertEqual(enriquecidas[0]["TituloOficialCBO"], "Técnico de enfermagem")
        self.assertEqual(enriquecidas[0]["TituloGrandeGrupoCBO"], "Técnicos de nível médio")
        self.assertEqual(enriquecidas[1]["StatusCorrespondenciaCBO"], "Ausente")
        self.assertEqual(enriquecidas[2]["StatusCorrespondenciaCBO"], "Marcador 000000")
        self.assertEqual(enriquecidas[1]["TituloOficialCBO"], "")

    def test_carrega_zip_temporario(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "cbo.zip"
            with zipfile.ZipFile(caminho, "w") as zf:
                for nome, membro in ARQUIVOS.items():
                    codigo = {"grande_grupo": "3", "subgrupo_principal": "32", "subgrupo": "322", "familia": "3222", "ocupacao": "322205"}[nome]
                    titulo = "Técnico de enfermagem" if nome == "ocupacao" else f"Título {nome}"
                    conteudo = io.StringIO(newline="")
                    escritor = csv.writer(conteudo, delimiter=";", lineterminator="\r\n")
                    escritor.writerow(["CODIGO", "TITULO"])
                    escritor.writerow([codigo, titulo])
                    zf.writestr(membro, conteudo.getvalue().encode("cp1252"))
            tabelas, contagens = carregar_referencia(caminho)
            self.assertEqual(contagens["ocupacao"], 1)
            self.assertEqual(tabelas["ocupacao"]["322205"], "Técnico de enfermagem")

    def test_nao_sobrescreve_destino_existente(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "candidato.csv"
            destino.write_text("conteudo local", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                _escrever_candidata(destino, [{"campo": "valor"}])
            self.assertEqual(destino.read_text(encoding="utf-8"), "conteudo local")


if __name__ == "__main__":
    unittest.main()
