import unittest
from fractions import Fraction

from cast_lab import (
    CALL_REDUCTION, JOB_REDUCTION, WORKFLOWS,
    amdahl_required_elimination, implied_call_share,
    max_only_mean_floor, remaining, reported_cells,
    rounding_interval, speedup, toy_breakeven_contention,
    toy_group_latency,
)


class TestCastLab(unittest.TestCase):
    def test_remaining(self):
        self.assertEqual(remaining(CALL_REDUCTION), Fraction(14, 25))
        self.assertEqual(remaining(JOB_REDUCTION), Fraction(29, 50))

    def test_speedup(self):
        self.assertEqual(speedup(CALL_REDUCTION), Fraction(25, 14))
        self.assertEqual(speedup(JOB_REDUCTION), Fraction(50, 29))

    def test_rounding_interval(self):
        lo, hi = rounding_interval(44)
        self.assertEqual((lo, hi), (Fraction(87, 200), Fraction(89, 200)))
        # speedup tương ứng nằm trong [1,77; 1,80]
        self.assertLess(Fraction(176, 100), speedup(lo))
        self.assertLess(speedup(hi), Fraction(181, 100))

    def test_max_only_mean_floor(self):
        self.assertEqual(max_only_mean_floor(CALL_REDUCTION, WORKFLOWS),
                         Fraction(11, 100))
        self.assertEqual(max_only_mean_floor(JOB_REDUCTION, WORKFLOWS),
                         Fraction(21, 200))

    def test_amdahl(self):
        # prefill miss chiếm 50% nền -> phải loại 88% của nó
        self.assertEqual(
            amdahl_required_elimination(CALL_REDUCTION, Fraction(1, 2)),
            Fraction(22, 25))
        # chiếm đúng 44% -> phải loại 100%
        self.assertEqual(
            amdahl_required_elimination(CALL_REDUCTION, CALL_REDUCTION), 1)
        # chiếm 40% -> bất khả thi chỉ bằng thành phần này
        self.assertGreater(
            amdahl_required_elimination(CALL_REDUCTION, Fraction(2, 5)), 1)

    def test_implied_call_share(self):
        self.assertEqual(implied_call_share(CALL_REDUCTION, JOB_REDUCTION),
                         Fraction(21, 22))

    def test_reported_cells(self):
        self.assertEqual(reported_cells(2, WORKFLOWS), Fraction(1, 4))

    def test_toy_solo(self):
        lat = toy_group_latency(1, Fraction(60), Fraction(40),
                                Fraction(1, 10), Fraction(0))
        self.assertEqual(lat, 100)

    def test_toy_group_wins_low_contention(self):
        solo = toy_group_latency(1, Fraction(60), Fraction(40),
                                 Fraction(1, 20), Fraction(0))
        grouped = toy_group_latency(4, Fraction(60), Fraction(40),
                                    Fraction(1, 20), Fraction(3, 4))
        self.assertLess(grouped, solo)

    def test_toy_group_loses_high_contention(self):
        solo = toy_group_latency(1, Fraction(60), Fraction(40),
                                 Fraction(1, 2), Fraction(0))
        grouped = toy_group_latency(4, Fraction(60), Fraction(40),
                                    Fraction(1, 2), Fraction(3, 4))
        self.assertGreater(grouped, solo)

    def test_toy_breakeven(self):
        be = toy_breakeven_contention(4, Fraction(60), Fraction(40),
                                      Fraction(3, 4))
        self.assertEqual(be, Fraction(3, 8))
        at = toy_group_latency(4, Fraction(60), Fraction(40), be,
                               Fraction(3, 4))
        self.assertEqual(at, 100)

    def test_invalid_group(self):
        with self.assertRaises(ValueError):
            toy_group_latency(0, Fraction(1), Fraction(1),
                              Fraction(0), Fraction(0))
        with self.assertRaises(ValueError):
            toy_breakeven_contention(1, Fraction(1), Fraction(1),
                                     Fraction(1))


if __name__ == "__main__":
    unittest.main()
