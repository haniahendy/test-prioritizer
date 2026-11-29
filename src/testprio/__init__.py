"""Change-aware test prioritization.

Given which lines changed, which tests cover those lines, and each
test's recent outcomes and duration, rank the suite so the tests most
likely to catch the change run first - and greedily pick a small subset
when the budget only allows a few.
"""

from .rank import PrioritizedTest, TestInfo, prioritize, select_subset
from .io import load_coverage, load_history, load_changes

__all__ = ["PrioritizedTest", "TestInfo", "prioritize", "select_subset",
           "load_coverage", "load_history", "load_changes"]

__version__ = "0.1.0"
