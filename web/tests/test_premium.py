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
