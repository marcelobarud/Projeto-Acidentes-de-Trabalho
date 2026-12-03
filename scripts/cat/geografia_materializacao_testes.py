"""Testes unitários offline das chaves e estados geográficos do candidato."""

from __future__ import annotations

import unittest

try:
    from .geografia_materializacao import (
        AUSENTE, SEM_CORRESPONDENCIA, CAMPOS_PROJECAO_B, _chave, _classificar_uf,
        _chave_anatomica, _projetar_linha_fonte, _validar_projecao_fonte,
    )
except ImportError:
    from geografia_materializacao import (
        AUSENTE, SEM_CORRESPONDENCIA, CAMPOS_PROJECAO_B, _chave, _classificar_uf,
        _chave_anatomica, _projetar_linha_fonte, _validar_projecao_fonte,
    )


class TestesMaterializacaoGeografica(unittest.TestCase):
    def test_chave_preserva_valor_e_normaliza_somente_vazio(self):
        self.assertEqual(_chave("São Paulo"), "São Paulo")
        self.assertEqual(_chave("   "), AUSENTE)
        with self.assertRaisesRegex(ValueError, "reservad"):
            _chave(AUSENTE)

    def test_correspondencia_uf_oficial_por_nome_normalizado(self):
        estados = {"sao paulo": {"codigo_uf": "35", "sigla": "SP"}}
        chave, estado, status = _classificar_uf("  SÃO PAULO ", estados)
        self.assertEqual((chave, estado["sigla"], status), ("35", "SP", "Correspondência oficial"))

    def test_marcadores_e_valores_nao_reconhecidos_mantem_status(self):
        estados = {"sao paulo": {"codigo_uf": "35", "sigla": "SP"}}
        self.assertEqual(_classificar_uf("Zerado", estados)[::2], (AUSENTE, "Ausente"))
        self.assertEqual(_classificar_uf("Estado inesperado", estados)[::2],
                         (SEM_CORRESPONDENCIA, "Sem correspondência"))

    def test_chave_anatomica_reproduzivel(self):
        registro = {
            "parte_corpo_original": "Mão",
            "grupo_anatomico": "Maos",
            "subregiao_anatomica": "Dedos da mão",
            "status_mapeamento_anatomico": "correspondencia_inequivoca",
            "regiao_visualizavel": "sim",
        }
        self.assertEqual(_chave_anatomica(registro), _chave_anatomica(registro))
        self.assertTrue(_chave_anatomica(registro).isdigit())

    def test_projecao_bruto_plano_reexecuta_todos_os_campos(self):
        row = [""] * 27
        row[0] = "Máquina"
        row[2] = "123456"
        row[6] = "0111"
        row[11] = "Não"
        row[13] = "Fratura"
        row[15] = "Mão (exceto punho ou dedos)"
        row[16] = "Feminino"
        row[17] = "Típico"
        row[22] = "15/03/2026"
        row[23] = "10/02/1990"
        row[24] = "16/03/2026"
        plana = _projetar_linha_fonte(row, "RID-TESTE", "2026-03", 2)
        self.assertEqual(tuple(plana), CAMPOS_PROJECAO_B)
        _validar_projecao_fonte(row, plana, "RID-TESTE", "2026-03", 2)

    def test_projecao_bruto_plano_bloqueia_divergencia_sem_expor_valores(self):
        row = [""] * 27
        row[22] = "15/03/2026"
        row[23] = "10/02/1990"
        row[24] = "16/03/2026"
        plana = _projetar_linha_fonte(row, "RID-TESTE", "2026-03", 2)
        plana["sexo_original"] = "valor diferente"
        with self.assertRaisesRegex(ValueError, "sexo_original") as erro:
            _validar_projecao_fonte(row, plana, "RID-TESTE", "2026-03", 2)
        self.assertNotIn("valor diferente", str(erro.exception))


if __name__ == "__main__":
    unittest.main()
