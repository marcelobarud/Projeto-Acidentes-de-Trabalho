import json
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import configurar_powerbi as configurar


class ConfigurarPowerBITest(unittest.TestCase):
    def setUp(self):
        area = self.enterContext(TemporaryDirectory())
        self.raiz = Path(area)
        self.base, self.expressao, self.config = configurar.caminhos(self.raiz)
        self.base.mkdir(parents=True)
        self.expressao.parent.mkdir(parents=True)
        self.expressao.write_bytes(
            b'expression CaminhoPublicacaoCAT = "" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\r\n'
            b'\r\nexpression Outra = "preservar"\r\n'
        )
        self.manifests = {}
        self.criar_snapshot("snapshot-aaaaaaaaaaaaaaaaaaaaaaaa", identidade="a" * 64)
        self.criar_snapshot("snapshot-bbbbbbbbbbbbbbbbbbbbbbbb", identidade="b" * 64)
        self.ativo = "snapshot-aaaaaaaaaaaaaaaaaaaaaaaa"
        self._patch_validar = self.enterContext(patch.object(configurar, "validar_snapshot"))
        self._patch_validar_v3 = self.enterContext(patch.object(configurar, "validar_snapshot_v3"))
        self._patch_desktop = self.enterContext(patch.object(configurar, "_desktop_aberto", return_value=False))

    def criar_snapshot(self, nome, *, identidade):
        pasta = self.base / nome
        pasta.mkdir()
        manifesto = {
            "contrato": "cat-dimensional-v2", "politica": "B-2026-v1", "snapshot": nome,
            "identidade_publicacao": identidade, "registros": 624852,
        }
        (pasta / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
        self.manifests[nome] = manifesto
        return manifesto

    def criar_snapshot_v3(self):
        identidade = "c" * 64
        nome = "snapshot-v3-" + identidade[:24]
        pasta = self.base / nome
        pasta.mkdir()
        manifesto = {
            "contrato": "cat-dimensional-v3",
            "versao_regras": "cat-dimensional-v3-integracao-geografia-r1",
            "ativado": False,
            "snapshot": nome,
            "identidade_publicacao": identidade,
            "registros": 624852,
            "origem": {"snapshot_v2": self.ativo},
            "tabelas": {"AuditoriaGeografiaUF": {"linhas": 624852}, "DimUFEmpregador": {"linhas": 29}},
        }
        (pasta / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
        return nome, manifesto

    def apontar_ativo(self, nome):
        manifesto = self.manifests[nome]
        (self.base / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
        self.ativo = nome

    def configurar_com_validacao(self, *args, **kwargs):
        return configurar.configurar(self.raiz, *args, **kwargs)

    def test_bootstrap_escolhe_ativo_e_preserva_o_resto_do_tmdl(self):
        self.apontar_ativo(self.ativo)
        original = self.expressao.read_bytes()
        resultado = self.configurar_com_validacao()
        novo = self.expressao.read_bytes()
        match, valor = configurar._ler_parametro(novo)
        match_original, _ = configurar._ler_parametro(original)
        self.assertEqual(valor, str((self.base / self.ativo).resolve()))
        restaurado = (novo[:match.start()] + match_original.group(1) + match_original.group(2)
                      + match_original.group(3) + novo[match.end():])
        self.assertEqual(restaurado, original)
        self.assertIn(b"\r\n", novo)
        self.assertIn(b'expression Outra = "preservar"\r\n', novo)
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8")), {
            "versao": configurar.VERSAO_CONFIG, "snapshot": self.ativo,
        })
        self.assertEqual(resultado["status"], "configurado")

    def test_configuracao_local_reaplica_se_o_valor_do_tmdl_for_limpo(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        self.expressao.write_bytes(configurar.REGEX_PARAMETRO.sub(
            lambda match: match.group(1) + b'""' + match.group(3), self.expressao.read_bytes(), count=1,
        ))
        self.configurar_com_validacao()
        _, valor = configurar._ler_parametro(self.expressao.read_bytes())
        self.assertEqual(valor, str((self.base / self.ativo).resolve()))

    def test_nao_muda_snapshot_pinado_sem_selecao_explicita(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        pinado = self.ativo
        self.apontar_ativo("snapshot-bbbbbbbbbbbbbbbbbbbbbbbb")
        antes = self.config.read_bytes()
        resultado = self.configurar_com_validacao()
        self.assertEqual(resultado["snapshot"], pinado)
        self.assertTrue(resultado["atualizacao_explicita_necessaria"])
        self.assertEqual(self.config.read_bytes(), antes)

    def test_troca_de_snapshot_exige_selecao_explicita_e_valida(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        novo = "snapshot-bbbbbbbbbbbbbbbbbbbbbbbb"
        resultado = self.configurar_com_validacao(snapshot_explicito=novo)
        _, valor = configurar._ler_parametro(self.expressao.read_bytes())
        self.assertEqual(resultado["snapshot"], novo)
        self.assertEqual(valor, str((self.base / novo).resolve()))
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8"))["snapshot"], novo)

    def test_selecao_v3_explicita_valida_e_pina_sem_mudar_o_ponteiro(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        ativo_antes = (self.base / "manifesto.json").read_bytes()
        novo, manifesto = self.criar_snapshot_v3()
        resultado = self.configurar_com_validacao(snapshot_explicito=novo)
        _, valor = configurar._ler_parametro(self.expressao.read_bytes())
        self.assertEqual(resultado["snapshot"], novo)
        self.assertEqual(valor, str((self.base / novo).resolve()))
        self.assertTrue(resultado["atualizacao_explicita_necessaria"])
        self.assertEqual((self.base / "manifesto.json").read_bytes(), ativo_antes)
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8"))["snapshot"], novo)
        self._patch_validar_v3.assert_any_call(self.base / novo, manifesto)
        self.assertTrue(configurar.configurar(self.raiz, verificar=True)["status"] == "válido")

    def test_rejeita_candidato_v3_reprovado_sem_alterar_parametro_ou_config(self):
        self.apontar_ativo(self.ativo)
        novo, _ = self.criar_snapshot_v3()
        antes = self.expressao.read_bytes()
        self._patch_validar_v3.side_effect = ValueError("origem v2 divergente")
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "origem v2 divergente"):
            self.configurar_com_validacao(snapshot_explicito=novo)
        self.assertEqual(self.expressao.read_bytes(), antes)
        self.assertFalse(self.config.exists())

    def test_nao_seleciona_v3_a_partir_do_ponteiro_ativo(self):
        nome, manifesto = self.criar_snapshot_v3()
        (self.base / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
        antes = self.expressao.read_bytes()
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "ponteiro ativo"):
            self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), antes)
        self.assertFalse(self.config.exists())

    def test_verificar_e_somente_leitura(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        tmdl_antes, config_antes = self.expressao.read_bytes(), self.config.read_bytes()
        self._patch_desktop.return_value = True
        resultado = self.configurar_com_validacao(verificar=True)
        self.assertEqual(resultado["status"], "válido")
        self.assertEqual(self.expressao.read_bytes(), tmdl_antes)
        self.assertEqual(self.config.read_bytes(), config_antes)

    def test_rejeita_tmdl_divergente_da_configuracao_local_sem_escrever(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        self.expressao.write_bytes(configurar.REGEX_PARAMETRO.sub(
            lambda match: match.group(1) + b'"outro-caminho"' + match.group(3), self.expressao.read_bytes(), count=1,
        ))
        antes = self.expressao.read_bytes()
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "aponta para outro caminho"):
            self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), antes)

    def test_rejeita_snapshot_reprovado_sem_mudar_parametro_ou_config(self):
        self.apontar_ativo(self.ativo)
        expressao_antes = self.expressao.read_bytes()
        self._patch_validar.side_effect = ValueError("hash divergente")
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "hash divergente"):
            self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), expressao_antes)
        self.assertFalse(self.config.exists())

    def test_recusa_tmdl_inesperado_sem_alterar_configuracao(self):
        self.apontar_ativo(self.ativo)
        self.expressao.write_bytes(b'expression CaminhoPublicacaoCAT = "" meta [outra sintaxe]\n')
        antes = self.expressao.read_bytes()
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "declaração compatível"):
            self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), antes)
        self.assertFalse(self.config.exists())

    def test_recusa_desktop_aberto(self):
        self.apontar_ativo(self.ativo)
        self._patch_desktop.return_value = True
        antes = self.expressao.read_bytes()
        with self.assertRaisesRegex(configurar.ErroConfiguracao, "Feche o PBIP"):
            self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), antes)
        self.assertFalse(self.config.exists())

    def test_falha_ao_gravar_config_reverte_parametro_sem_perder_valor(self):
        self.apontar_ativo(self.ativo)
        antes_tmdl = self.expressao.read_bytes()
        with patch.object(configurar, "_gravar_config", side_effect=OSError("falha simulada")):
            with self.assertRaisesRegex(configurar.ErroConfiguracao, "falha simulada"):
                self.configurar_com_validacao()
        self.assertEqual(self.expressao.read_bytes(), antes_tmdl)
        self.assertFalse(self.config.exists())

    def test_troca_explicita_com_falha_de_config_preserva_pin_anterior(self):
        self.apontar_ativo(self.ativo)
        self.configurar_com_validacao()
        antes_tmdl, antes_config = self.expressao.read_bytes(), self.config.read_bytes()
        novo = "snapshot-bbbbbbbbbbbbbbbbbbbbbbbb"
        with patch.object(configurar, "_gravar_config", side_effect=OSError("falha simulada")):
            with self.assertRaisesRegex(configurar.ErroConfiguracao, "falha simulada"):
                self.configurar_com_validacao(snapshot_explicito=novo)
        self.assertEqual(self.expressao.read_bytes(), antes_tmdl)
        self.assertEqual(self.config.read_bytes(), antes_config)

    def test_cli_ajuda_carrega_imports_como_script_direto(self):
        resultado = subprocess.run(
            [sys.executable, str(Path(configurar.__file__).resolve()), "--help"],
            capture_output=True, check=False,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn(b"--verificar", resultado.stdout)

    def test_execucoes_concorrentes_serializam_parametro_e_config(self):
        self.apontar_ativo(self.ativo)
        entrou, liberar = Event(), Event()
        executar = configurar._configurar_bloqueado

        def pausar(raiz, **opcoes):
            entrou.set()
            self.assertTrue(liberar.wait(timeout=3))
            return executar(raiz, **opcoes)

        nomes = [self.ativo, "snapshot-bbbbbbbbbbbbbbbbbbbbbbbb"]
        with ThreadPoolExecutor(max_workers=2) as executor:
            with patch.object(configurar, "_configurar_bloqueado", side_effect=pausar):
                primeira = executor.submit(self.configurar_com_validacao, snapshot_explicito=nomes[0])
                self.assertTrue(entrou.wait(timeout=3))
                segunda = executor.submit(self.configurar_com_validacao, snapshot_explicito=nomes[1])
                with self.assertRaisesRegex(configurar.ErroConfiguracao, "em andamento"):
                    segunda.result(timeout=3)
                liberar.set()
                resultado = primeira.result(timeout=3)
        self.assertEqual(resultado["snapshot"], nomes[0])
        config = json.loads(self.config.read_text(encoding="utf-8"))
        _, valor = configurar._ler_parametro(self.expressao.read_bytes())
        self.assertEqual(Path(valor).name, config["snapshot"])


if __name__ == "__main__":
    unittest.main()
