from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from backend.analytics import Filters, analyse, load_metadata
from backend.snapshot import connect, validate_snapshot


class SnapshotTest(TestCase):
    def test_missing_snapshot(self):
        with TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "Snapshot incompleto"):
                validate_snapshot(Path(folder))

    def test_rejects_manifest_with_different_identity(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "manifesto.json").write_text('{"snapshot":"outro"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "não corresponde"):
                validate_snapshot(path)


class AnalyticsTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.connection = connect()
        cls.addClassCleanup(cls.connection.close)

    def run_case(self, expected, **filters):
        result = analyse(self.connection, Filters(**filters))
        self.assertEqual(result.indicators.total, expected)
        return result

    def test_general_and_clear(self):
        result = self.run_case(624843)
        self.assertEqual(result.indicators.eligible, 525062)
        self.assertEqual(result.indicators.outside, 99781)
        self.assertAlmostEqual(result.indicators.coverage, 525062 / 624843)
        hands = result.anatomy[0]
        self.assertEqual((hands.key, hands.total, hands.rank), ("Maos", 174698, 1))
        self.assertAlmostEqual(hands.overall_share, 174698 / 624843)
        self.assertAlmostEqual(hands.eligible_share, 174698 / 525062)
        self.assertEqual(sum(row.total for row in result.anatomy), 624843)
        self.assertEqual(sum(row.eligible for row in result.anatomy), 525062)
        self.run_case(174698, anatomy=["Maos", "Maos"])
        self.run_case(624843)

    def test_disease_and_anatomy(self):
        disease = self.run_case(17605, types=["Doença"])
        hands = self.run_case(589, types=["Doença"], anatomy=["Maos"])
        self.assertEqual((disease.indicators.eligible, disease.indicators.outside), (7767, 9838))
        self.assertEqual(hands.indicators.coverage, disease.indicators.coverage)
        row = next(row for row in hands.anatomy if row.key == "Maos")
        self.assertAlmostEqual(row.overall_share, 589 / 17605)
        self.assertAlmostEqual(row.eligible_share, 589 / 7767)

    def test_cnae_and_reverse_cross_filter(self):
        cnae = self.run_case(56402, cnae=["8610"])
        self.assertEqual((cnae.indicators.eligible, cnae.indicators.outside), (48694, 7708))
        self.run_case(23464, cnae=["8610"], anatomy=["Maos"])
        source = self.run_case(174698, anatomy=["Maos"])
        cross = self.run_case(23464, anatomy=["Maos"], ranking_cnae=["8610"])
        self.assertEqual(cross.ranking, source.ranking)
        self.assertEqual(cross.indicators.general_base, 56402)
        self.assertEqual(cross.indicators.eligible_base, 48694)

    def test_multiple_and_empty(self):
        self.run_case(253736, anatomy=["Maos", "Pes"])
        self.run_case(180421, types=["Doença", "Trajeto"])
        self.run_case(39898, cbo=["322205"])
        first = analyse(self.connection, Filters(months=[1])).indicators.total
        last = analyse(self.connection, Filters(months=[9])).indicators.total
        self.run_case(first + last, months=[1, 9])
        result = self.run_case(None, months=[1], cnae=["0011"])
        self.assertIsNone(result.indicators.coverage)
        self.assertIsNone(result.indicators.eligible)
        self.assertIsNone(result.indicators.outside)
        self.assertEqual(result.anatomy, [])
        self.assertEqual(result.ranking, [])
        self.assertEqual(self.run_case(1, cnae=["0011"]).indicators.outside, 0)

    def test_metadata_preserves_order_and_keys(self):
        metadata = load_metadata(self.connection)
        self.assertEqual([o.key for o in metadata.months], list(map(str, range(1, 10))))
        self.assertEqual((metadata.months[0].label, metadata.months[-1].label), ("Janeiro", "Setembro"))
        self.assertIn("0011", [o.key for o in metadata.cnae])
        self.assertIn("000000", [o.key for o in metadata.cbo])
