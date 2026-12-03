"""Testes unitários locais da leitura da referência e dos códigos geográficos."""

from __future__ import annotations

import tempfile
import os
import unittest
import zipfile
from pathlib import Path

from geografia_integracao import (
    _ler_dtb_ods,
    _normalizar,
    _parse_codigo_municipio,
    _particao_percentual_publicavel,
    _percentual_codigo_municipal_publicavel,
    _tem_celula_pequena,
)


def _ods_fixture(codigos: tuple[str, ...]) -> Path:
    linhas = [
        ["TÍTULO: teste"],
        ["RELATÓRIO DTB"],
        ["UF: Brasil"],
        ["DATA BASE: 31/12/2025"],
        [],
        ["UF", "Nome_UF", "Região Geográfica Intermediária", "Nome Região Geográfica Intermediária",
         "Região Geográfica Imediata", "Nome Região Geográfica Imediata", "Município",
         "Código Município Completo", "Nome_Município"],
    ]
    for indice, codigo in enumerate(codigos):
        linhas.append(["35", "São Paulo", "3501", "Campinas", "350001", "Campinas", "00001",
                       codigo, f"Município {indice}"])
    conteudo = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">',
        "<office:body><office:spreadsheet><table:table table:name=\"DTB\">",
    ]
    for linha in linhas:
        conteudo.append("<table:table-row>")
        for valor in linha:
            conteudo.append(f'<table:table-cell office:value-type="string"><text:p>{valor}</text:p></table:table-cell>')
        conteudo.append("</table:table-row>")
    conteudo.append("</table:table></office:spreadsheet></office:body></office:document-content>")
    with tempfile.TemporaryDirectory() as diretorio:
        caminho = Path(diretorio) / "fixture.ods"
        with zipfile.ZipFile(caminho, "w") as pacote:
            pacote.writestr("content.xml", "".join(conteudo).encode("utf-8"))
        # O caller precisa do fixture após o diretório temporário; materializa-o
        # em outro temporário por teste e remove ao final do caso.
        descritor, nome = tempfile.mkstemp(suffix=".ods")
        os.close(descritor)
        destino = Path(nome)
        destino.write_bytes(caminho.read_bytes())
    return destino


class TestesGeografia(unittest.TestCase):
    def test_normalizacao_apenas_acentos_espacos_e_caixa(self):
        self.assertEqual(_normalizar("  SÃO   PAULO "), "sao paulo")

    def test_sufixo_uf_so_e_removido_com_concordancia_do_codigo(self):
        self.assertEqual(_parse_codigo_municipio("355030-São Paulo-Sp", "SP"), ("355030", "São Paulo"))
        self.assertEqual(_parse_codigo_municipio("355030-São Paulo-Rj", "SP"), ("355030", "São Paulo-Rj"))
        self.assertEqual(_parse_codigo_municipio("000000-Ignorado", "SP"), (None, None))

    def test_percentual_municipal_suprimido_se_margem_fica_abaixo_de_vinte(self):
        self.assertIsNone(_percentual_codigo_municipal_publicavel(1000, 0, 1200))
        self.assertIsNone(_percentual_codigo_municipal_publicavel(1000, 1, 1200))
        self.assertIsNone(_percentual_codigo_municipal_publicavel(1000, 19, 1200))
        self.assertIsNone(_percentual_codigo_municipal_publicavel(1000, 983, 1200))
        self.assertEqual(_percentual_codigo_municipal_publicavel(1000, 20, 2000), 1.0)
        self.assertEqual(_percentual_codigo_municipal_publicavel(1000, 980, 2000), 49.0)
        self.assertIsNone(_percentual_codigo_municipal_publicavel(1000, 1000, 2000))
        with self.assertRaisesRegex(ValueError, "excedem"):
            _percentual_codigo_municipal_publicavel(999, 1000, 2000)

    def test_limiar_primario_em_zero_um_dezenove_e_vinte(self):
        for valor in (0, 1, 19):
            self.assertTrue(_tem_celula_pequena(valor))
            self.assertIsNone(_particao_percentual_publicavel(valor, 40, 100))
        self.assertFalse(_tem_celula_pequena(20))
        self.assertEqual(_particao_percentual_publicavel(20, 40, 100), 20.0)

    def test_supressao_complementar_oculta_todos_os_percentuais_da_particao(self):
        # A célula residual também é uma margem dedutível e participa da regra.
        self.assertIsNone(_particao_percentual_publicavel(40, 59, 100))
        self.assertIsNone(_particao_percentual_publicavel(40, 40, 99))
        self.assertEqual(_particao_percentual_publicavel(40, 40, 100), 40.0)
        with self.assertRaisesRegex(ValueError, "excedem"):
            _particao_percentual_publicavel(60, 50, 100)

    def test_dtv_ler_codigo_completo_e_prefixo_unico(self):
        caminho = _ods_fixture(("3550308", "3509502"))
        try:
            municipios, ufs, metadata = _ler_dtb_ods(caminho)
            self.assertEqual(set(municipios), {"355030", "350950"})
            self.assertEqual(municipios["355030"]["codigo_ibge"], "3550308")
            self.assertEqual(ufs["35"]["nome_uf"], "São Paulo")
            self.assertEqual(metadata["data_base"], "31/12/2025")
        finally:
            caminho.unlink(missing_ok=True)

    def test_dtv_rejeita_prefixo_duplicado(self):
        caminho = _ods_fixture(("3550308", "3550309"))
        try:
            with self.assertRaisesRegex(ValueError, "não são unívocos"):
                _ler_dtb_ods(caminho)
        finally:
            caminho.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
