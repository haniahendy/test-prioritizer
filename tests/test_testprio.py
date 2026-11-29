import unittest

from testprio import TestInfo, prioritize, select_subset


def make_suite():
    return {
        "test_login": TestInfo("test_login",
                               covers={"auth.py:10", "auth.py:11"},
                               runs_since_failure=0, duration_s=0.5),
        "test_signup": TestInfo("test_signup",
                                covers={"auth.py:10", "users.py:5"},
                                runs_since_failure=3, duration_s=1.0),
        "test_cart": TestInfo("test_cart",
                              covers={"cart.py:1", "cart.py:2"},
                              runs_since_failure=10**9, duration_s=0.2),
        "test_smoke": TestInfo("test_smoke",
                               covers={"misc.py:1"},
                               runs_since_failure=1, duration_s=0.1),
    }


class TestPrioritize(unittest.TestCase):
    def test_covering_failing_test_first(self):
        ranked = prioritize(make_suite(), {"auth.py:10"})
        self.assertEqual(ranked[0].name, "test_login")
        self.assertEqual(ranked[0].changed_lines_covered, 1)
        self.assertIn("failed last run", ranked[0].reason)

    def test_non_coverers_rank_below_coverers(self):
        ranked = prioritize(make_suite(), {"auth.py:11"})
        names = [t.name for t in ranked]
        self.assertEqual(names[0], "test_login")
        # Every non-coverer ranks below the coverer.
        for t in ranked[1:]:
            self.assertEqual(t.changed_lines_covered, 0)
        # Among non-coverers, more recent failure ranks higher.
        self.assertLess(names.index("test_smoke"), names.index("test_cart"))

    def test_recency_bonus_decays(self):
        suite = {
            "a": TestInfo("a", covers=set(), runs_since_failure=0, duration_s=1),
            "b": TestInfo("b", covers=set(), runs_since_failure=2, duration_s=1),
            "c": TestInfo("c", covers=set(), runs_since_failure=10**9,
                          duration_s=1),
        }
        ranked = prioritize(suite, set())
        self.assertEqual([t.name for t in ranked], ["a", "b", "c"])

    def test_deterministic_ties_by_name(self):
        suite = {n: TestInfo(n, covers={"x.py:1"}, runs_since_failure=10**9,
                             duration_s=1.0) for n in ("t2", "t1", "t3")}
        ranked = prioritize(suite, {"x.py:1"})
        self.assertEqual([t.name for t in ranked], ["t1", "t2", "t3"])


class TestSelectSubset(unittest.TestCase):
    def test_greedy_covers_distinct_lines(self):
        picked = select_subset(make_suite(),
                               {"auth.py:10", "auth.py:11", "users.py:5"},
                               budget=2)
        names = [t.name for t in picked]
        self.assertEqual(len(names), 2)
        # login covers auth.py:10+11; signup adds users.py:5.
        self.assertIn("test_login", names)
        self.assertIn("test_signup", names)

    def test_budget_respected(self):
        picked = select_subset(make_suite(), {"auth.py:10"}, budget=1)
        self.assertEqual(len(picked), 1)

    def test_zero_budget_rejected(self):
        with self.assertRaises(ValueError):
            select_subset(make_suite(), {"auth.py:10"}, budget=0)

    def test_fill_when_nothing_adds_coverage(self):
        picked = select_subset(make_suite(), {"nonexistent.py:1"}, budget=2)
        self.assertEqual(len(picked), 2)
        # Highest scores win: last-failed test_login first.
        self.assertEqual(picked[0].name, "test_login")


if __name__ == "__main__":
    unittest.main()
