"""Testes offline da auditoria agregada de anatomia."""

import unittest

from scripts.cat.auditoria_anatomica import AuditoriaAnatomica


def linha_rotulo(rotulo: str) -> list[str]:
    linha = [""] * 27
    linha[15] = rotulo
    return linha


def tratada(status: str, *, visivel: bool, grupo: str, tipo: str = "Típico", competencia: str = "2026-08") -> dict:
    return {
        "competencia_nominal": competencia,
        "status_mapeamento_anatomico": status,
        "regiao_visualizavel": "sim" if visivel else "nao",
        "grupo_anatomico": grupo,
        "tipo_acidente_original": tipo,
    }


class AuditoriaAnatomicaTests(unittest.TestCase):
    def test_cruza_status_elegibilidade_grupo_e_tipo(self) -> None:
        auditoria = AuditoriaAnatomica()
        auditoria.observar(
            linha_rotulo("Joelho"), tratada("correspondencia_inequivoca", visivel=True, grupo="Joelhos"))
        auditoria.observar(
            linha_rotulo("Partes múltiplas"), tratada("partes_multiplas", visivel=False, grupo="Multiplas",
                                                       tipo="Trajeto"))

        resultado = auditoria.resultado()["competencias"]["2026-08"]

        self.assertEqual(resultado["registros"], 2)
        self.assertEqual(resultado["classificacao_por_status"], {
            "correspondencia_inequivoca": 1, "partes_multiplas": 1,
        })
        self.assertEqual(resultado["reconciliacao_visual"], {
            "classificados_inequivocos_ou_regiao_ampla": 1,
            "elegiveis_para_silhueta": 1,
            "classificados_fora_da_silhueta": 0,
        })
        self.assertIn({
            "tipo_acidente": "trajeto", "status": "partes_multiplas",
            "elegibilidade": "fora_da_silhueta", "grupo": "Multiplas", "registros": 1,
        }, resultado["tipo_status_elegibilidade_e_grupo"])

    def test_reconciliacao_separa_inequívocos_e_regiao_ampla_fora_da_figura(self) -> None:
        auditoria = AuditoriaAnatomica()
        auditoria.observar(linha_rotulo("Crânio"), tratada("correspondencia_inequivoca", visivel=True, grupo="Cabeca"))
        auditoria.observar(linha_rotulo("Membros inferiores"), tratada("regiao_ampla", visivel=False, grupo="Inferiores"))
        auditoria.observar(linha_rotulo("Sistemas e aparelhos"), tratada("sistema_aparelho", visivel=False, grupo="Sistemas"))

        rec = auditoria.resultado()["janela"]["reconciliacao_visual"]
        self.assertEqual(rec["classificados_inequivocos_ou_regiao_ampla"], 2)
        self.assertEqual(rec["elegiveis_para_silhueta"], 1)
        self.assertEqual(rec["classificados_fora_da_silhueta"], 1)

    def test_suprime_rotulos_raros_e_todos_os_nao_mapeados(self) -> None:
        auditoria = AuditoriaAnatomica(limiar_divulgacao=3)
        for _ in range(3):
            auditoria.observar(linha_rotulo("Joelho"), tratada("correspondencia_inequivoca", visivel=True, grupo="Joelhos"))
        for _ in range(4):
            auditoria.observar(linha_rotulo("Rótulo novo confidencial"),
                               tratada("sem_correspondencia", visivel=False, grupo=""))
        auditoria.observar(linha_rotulo("Pé"), tratada("correspondencia_inequivoca", visivel=True, grupo="Pes"))

        rotulos = auditoria.resultado()["janela"]["rotulos"]

        self.assertEqual(rotulos["rotulos_divulgados"], [
            {"rotulo": "Joelho", "status": "correspondencia_inequivoca", "registros": 3},
        ])
        self.assertEqual(rotulos["rotulos_suprimidos"], 2)
        self.assertEqual(rotulos["registros_em_rotulos_suprimidos"], 5)
        self.assertNotIn("Rótulo novo confidencial", repr(auditoria.resultado()))

    def test_agrega_competencias_sem_perder_a_tabela_por_competencia(self) -> None:
        auditoria = AuditoriaAnatomica()
        auditoria.observar(linha_rotulo("Joelho"), tratada("correspondencia_inequivoca", visivel=True, grupo="Joelhos"))
        auditoria.observar(linha_rotulo("Joelho"), tratada("correspondencia_inequivoca", visivel=True,
                                                            grupo="Joelhos", competencia="2026-09"))

        resultado = auditoria.resultado()

        self.assertEqual(resultado["janela"]["registros"], 2)
        self.assertEqual(set(resultado["competencias"]), {"2026-08", "2026-09"})

    def test_rejeita_linha_com_largura_incompativel_ou_sem_competencia(self) -> None:
        auditoria = AuditoriaAnatomica()
        with self.assertRaisesRegex(ValueError, "27 campos"):
            auditoria.observar([""] * 26, tratada("ausente", visivel=False, grupo=""))
        with self.assertRaisesRegex(ValueError, "competência nominal"):
            auditoria.observar(linha_rotulo("Joelho"), {})


if __name__ == "__main__":
    unittest.main()
