from unittest import TestCase

from backend.analytics import Filters, analyse, load_metadata
from backend.premium import PremiumFilters, analyse_premium, load_premium_metadata
from backend.snapshot import connect


class PremiumTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = connect()
        cls.addClassCleanup(cls.db.close)

    def query(self, **filters):
        return analyse_premium(self.db, PremiumFilters(**filters))

    def test_reconciles_reference_aggregates(self):
        result = self.query()
        self.assertEqual(result.indicators, analyse(self.db, Filters()).indicators)
        self.assertEqual(sum(row.total for row in result.months), 624843)
        self.assertEqual(sum(row.total for row in result.age), 624843)
        self.assertEqual(sum(row.total for row in result.sex), 624843)
        self.assertEqual(sum(row.total for row in result.types), 624843)
        self.assertEqual(next(row.total for row in result.uf if row.key == "SP"), 210843)
        self.assertEqual(next(row.total for row in result.uf if row.key == "§AUSENTE§"), 22439)
        self.assertEqual(result.occupation[0].total, 39898)
        self.assertEqual(result.ranking[0].total, 56402)

    def test_matches_documented_power_bi_reconciliations(self):
        result = self.query()
        # Fase 4.3.1.1: occurrence, type, sex and age for the full base window.
        self.assertEqual({int(row.key): row.total for row in result.months}, dict(enumerate(
            [69676, 69599, 74163, 73624, 75130, 73193, 63916, 67011, 58531], 1)))
        self.assertEqual({row.key: row.total for row in result.types},
                         {"Típico": 444422, "Trajeto": 162816, "Doença": 17605})
        self.assertEqual({row.label.casefold(): row.total for row in result.sex},
                         {"masculino": 360672, "feminino": 225226, "não informado": 37856,
                          "indeterminado": 1089})
        self.assertEqual(sorted(row.total for row in result.age),
                         sorted([198548, 154327, 132686, 75897, 37856, 22212, 3317]))
        self.assertEqual([row.total for row in result.ranking],
                         [56402, 25419, 21896, 17814, 17639, 13037, 12935, 10041, 9335, 8636])
        self.assertEqual([row.total for row in result.occupation],
                         [39898, 38955, 28359, 14828, 13642, 10385, 9919, 9141, 9117, 8520])
        # Fases 4.3.1 and 4.3.2.1: each eligible region and all 27 official UFs.
        self.assertEqual([row.eligible for row in result.anatomy if row.eligible],
                         [174698, 79038, 64844, 64639, 52459, 35700, 19314, 15424, 9272, 6970, 2704])
        self.assertEqual({row.key: row.total for row in result.uf}, {
            "AC": 846, "AL": 3525, "AM": 7252, "AP": 784, "BA": 17605, "CE": 14017, "DF": 10399,
            "ES": 13328, "GO": 16524, "MA": 4403, "MG": 58589, "MS": 9440, "MT": 12306, "PA": 8882,
            "PB": 3862, "PE": 12889, "PI": 2492, "PR": 50921, "RJ": 43011, "RN": 3929, "RO": 3572,
            "RR": 1046, "RS": 46650, "SC": 40723, "SE": 2628, "SP": 210843, "TO": 1938, "§AUSENTE§": 22439,
        })
        self.assertAlmostEqual(result.indicators.coverage, 525062 / 624843, places=9)
        self.assertAlmostEqual(210843 / result.geographic_base, 210843 / 624843, places=9)

    def test_unions_dimensions_and_keeps_unknown_categories(self):
        self.assertEqual(self.query(months=[1, 2]).indicators.total, 69676 + 69599)
        self.assertEqual(self.query(ufs=["SP", "MG"]).indicators.total, 210843 + 58589)
        self.assertEqual(self.query(cnae=["§AUSENTE§"]).indicators.total, 21896)
        self.assertEqual(self.query(cbo=["000000"]).indicators.total, 6)
        self.assertEqual(self.query(ufs=["§AUSENTE§"]).indicators.total, 22439)

    def test_combines_selection_and_preserves_source_denominators(self):
        result = self.query(anatomy=["Maos"], chart_types=["Doença"])
        self.assertEqual(result.indicators.total, 589)
        self.assertEqual(result.indicators.general_base, 17605)
        self.assertEqual(result.indicators.eligible_base, 7767)
        self.assertEqual(sum(row.total for row in result.types), 174698)
        geographic = self.query(ufs=["SP"])
        self.assertEqual(geographic.indicators.total, 210843)
        self.assertEqual(geographic.geographic_base, 624843)
        self.assertEqual(sum(row.total for row in geographic.sex), 210843)
        cnae = self.query(ranking_cnae=["8610"])
        self.assertEqual(cnae.indicators.total, 56402)
        self.assertEqual(cnae.cnae_base, 624843)
        self.assertEqual(cnae.cbo_base, 56402)

    def test_empty_results(self):
        result = self.query(months=[1], cnae=["0011"])
        self.assertIsNone(result.indicators.total)
        self.assertIsNone(result.indicators.coverage)
        self.assertEqual(result.months, [])
        self.assertEqual(result.uf, [])

    def test_classification_labels_match_rankings_and_preserve_keys(self):
        original = load_metadata(self.db)
        premium = load_premium_metadata(self.db, original)
        cnae = {row.key: row.label for row in premium.cnae}
        cbo = {row.key: row.label for row in premium.cbo}
        self.assertEqual(list(cnae), [row.key for row in original.cnae])
        self.assertEqual(list(cbo), [row.key for row in original.cbo])
        self.assertEqual(cnae["8610"], "ATIVIDADES DE ATENDIMENTO HOSPITALAR")
        self.assertEqual(cbo["322205"], "Técnico de enfermagem")
        self.assertEqual(cnae["§AUSENTE§"], "Sem informação")
        self.assertEqual(cnae["0011"], "0011 · Sem correspondência")
        self.assertEqual(cbo["000000"], "000000 · marcador de ausência")
        self.assertTrue(any(label.endswith(" · Sem correspondência") for label in cbo.values()))
        result = self.query()
        self.assertTrue(all(cnae[row.key] == row.label for row in result.ranking))
        self.assertTrue(all(cbo[row.key] == row.label for row in result.occupation))
