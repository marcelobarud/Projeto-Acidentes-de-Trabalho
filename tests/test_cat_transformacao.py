from __future__ import annotations

import csv
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
import zipfile

from scripts.cat.transformacao import CAMPOS_SAIDA, CONTRATO, LAYOUT, ErroTransformacao, processar


def line(**changes: str) -> list[str]:
    row = [""] * 27
    row[0] = "Maquina, ferramenta"
    row[1] = "2026/08"
    row[2] = "001234"
    row[3] = "Ocupacao descrita"
    row[4] = ""
    row[5] = "Em Branco"
    row[6] = "0012"
    row[7] = "Atividade"
    row[8] = "Empregador"
    row[9] = "Pa"
    row[10] = "Empregado"
    row[11] = "Não"
    row[12] = "355030-São Paulo"
    row[13] = "Fratura"
    row[14] = "Internet"
    row[15] = "Dedo"
    row[16] = "Feminino"
    row[17] = "Típico"
    row[18] = "Maranhão"
    row[19] = "São Paulo"
    row[20] = "0000/00"
    row[21] = "2026/08"
    row[22] = "15/08/2026"
    row[23] = "01/04/1990"
    row[24] = "01/09/2026"
    row[25] = "Cpf"
    row[26] = "12345678901"
    for key, value in changes.items():
        row[int(key)] = value
    return row


def fixture(path: Path, records: list[list[str]]) -> None:
    text = io.StringIO(newline="")
    writer = csv.writer(text, delimiter=";", lineterminator="\n")
    writer.writerow(LAYOUT)
    writer.writerows(records)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("dados.csv", text.getvalue().encode("cp1252"))


class TransformacaoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def origem(self, path: Path) -> dict:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return {
            "catalogo": "inss-cat-atual", "recurso": "abc", "nome": "Piloto",
            "competencia": "2026-08", "url": "https://example.invalid/arquivo.zip",
            "sha256": digest, "bytes": path.stat().st_size,
            "coleta_utc": "2026-11-29T00:00:00Z", "caminho": path,
        }

    def transform(self, records: list[list[str]]) -> tuple[dict, list[dict[str, str]], object]:
        source = self.root / "piloto.zip"
        destination = self.root / "output.csv"
        fixture(source, records)
        quality, repeats = processar(self.origem(source), destination)
        with destination.open(encoding="utf-8", newline="") as stream:
            output = list(csv.DictReader(stream, delimiter=";"))
        return quality, output, repeats

    def test_schema_datas_codigos_privacidade_e_classificacao_conservadora(self) -> None:
        quality, output, _ = self.transform([line()])
        record = output[0]
        self.assertEqual(len(record), len(CAMPOS_SAIDA))
        self.assertEqual(quality["contrato"], CONTRATO)
        self.assertEqual(quality["lidos"], quality["processados"])
        self.assertEqual(record["cbo_codigo"], "001234")
        self.assertEqual(record["cnae_codigo"], "0012")
        self.assertEqual(record["data_acidente"], "2026-08-15")
        self.assertEqual(record["data_emissao_cat"], "2026-09-01")
        self.assertEqual(record["faixa_etaria_na_ocorrencia"], "30–39")
        self.assertEqual(record["grupo_anatomico"], "Maos")
        self.assertNotIn("12345678901", str(record))
        self.assertNotIn("1990", str(record))
        self.assertEqual(record["status_uf_ocorrencia"], "bloqueada_para_analise")
        self.assertEqual(record["status_cid10"], "bloqueado_para_analise")

    def test_datas_mensais_nao_inventam_dia_nem_calculam_idade(self) -> None:
        quality, output, _ = self.transform([line(**{"1": "2026/08", "22": "2026/08", "23": "1990/04"})])
        record = output[0]
        self.assertEqual(record["data_acidente"], "2026-08")
        self.assertEqual(record["faixa_etaria_na_ocorrencia"], "")
        self.assertEqual(quality["datas"]["distribuicao_ocorrencia_por_mes"], {"2026-08": 1})
        self.assertEqual(quality["datas"]["distribuicao_emissao_por_mes"], {"2026-09": 1})

    def test_datas_invalidas_nao_descartam_registro_e_contam_em_qualidade(self) -> None:
        quality, output, _ = self.transform([line(**{"22": "31/02/2026", "15": "Categoria inédita"})])
        self.assertEqual(quality["lidos"], quality["processados"])
        self.assertEqual(output[0]["data_acidente"], "")
        self.assertEqual(output[0]["status_data_ocorrencia"], "invalida")
        self.assertEqual(output[0]["status_mapeamento_anatomico"], "sem_correspondencia")
        self.assertEqual(quality["datas"]["data_acidente"]["invalida"], 1)

    def test_ausencias_e_cabecalho_repetido_contabilizados(self) -> None:
        quality, output, repeats = self.transform([line(), list(LAYOUT), line()])
        self.assertEqual(len(output), 2)
        self.assertEqual(quality["cabecalhos_repetidos"], 1)
        self.assertEqual(quality["linhas_identicas_excedentes"], 1)
        self.assertEqual(sum(repeats.values()), 2)

    def test_preserva_categoria_indeterminado_e_rotulo_nic(self) -> None:
        _, output, _ = self.transform([line(**{"16": "Indeterminado", "15": "Cabeça, NIC"})])
        self.assertEqual(output[0]["sexo_original"], "Indeterminado")
        self.assertEqual(output[0]["parte_corpo_original"], "Cabeça, NIC")
        self.assertEqual(output[0]["grupo_anatomico"], "Cabeca")
        self.assertEqual(output[0]["status_mapeamento_anatomico"], "regiao_ampla")

    def test_cnae_0000_e_ausencia_com_original_preservado_e_dedo_do_pe_nao_e_mao(self) -> None:
        _, output, _ = self.transform([line(**{"6": "0000", "15": "Dedo do pé"})])
        self.assertEqual(output[0]["cnae_codigo"], "")
        self.assertEqual(output[0]["cnae_codigo_original"], "0000")
        self.assertEqual(output[0]["status_mapeamento_anatomico"], "sem_correspondencia")
        self.assertEqual(output[0]["grupo_anatomico"], "")

    def test_rejeita_layout_incompatível_sem_exibir_valores_fonte(self) -> None:
        source = self.root / "incompativel.zip"
        with zipfile.ZipFile(source, "w") as archive:
            archive.writestr("dados.csv", b"identificador;valor\nsegredo;privado\n")
        with self.assertRaisesRegex(ErroTransformacao, "Leiaute incompatível"):
            processar(self.origem(source), self.root / "out.csv")

    def test_rejeita_linha_de_formato_invalido_sem_expor_linha(self) -> None:
        source = self.root / "linha.zip"
        with zipfile.ZipFile(source, "w") as archive:
            archive.writestr("dados.csv", (";".join(LAYOUT) + "\nPESSOAL;\n").encode("cp1252"))
        with self.assertRaisesRegex(ErroTransformacao, "Registro lógico 1: esperadas 27 colunas, recebidas 2") as error:
            processar(self.origem(source), self.root / "out.csv")
        self.assertNotIn("PESSOAL", str(error.exception))


if __name__ == "__main__":
    unittest.main()
