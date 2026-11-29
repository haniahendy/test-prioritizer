"""Ranking and budgeted selection.

Score per test = (changed lines it covers) * coverage_weight
               + failure_recency_bonus
               - duration_penalty * seconds
Failure recency: a test that failed on its most recent recorded run gets
the full bonus; the bonus halves for each passing run since. Tests that
cover nothing changed still rank, below all covering tests, by recency.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

COVERAGE_WEIGHT = 10.0
FAILURE_BONUS = 25.0
DURATION_PENALTY = 0.05


@dataclass
class TestInfo:
    name: str
    covers: Set[str] = field(default_factory=set)  # "file:line" strings
    runs_since_failure: int = 10**9   # large = never failed in history
    duration_s: float = 1.0


@dataclass
class PrioritizedTest:
    name: str
    score: float
    changed_lines_covered: int
    reason: str


def _recency_bonus(runs_since_failure: int) -> float:
    if runs_since_failure >= 10**9:
        return 0.0
    return FAILURE_BONUS / (2 ** runs_since_failure)


def prioritize(tests: Dict[str, TestInfo],
               changed_lines: Set[str]) -> List[PrioritizedTest]:
    """Rank tests: coverers of changed lines first, then by recency."""
    ranked: List[PrioritizedTest] = []
    for name, info in tests.items():
        covered = info.covers & changed_lines
        score = (COVERAGE_WEIGHT * len(covered)
                 + _recency_bonus(info.runs_since_failure)
                 - DURATION_PENALTY * info.duration_s)
        if covered:
            reason = f"covers {len(covered)} changed line(s)"
            if info.runs_since_failure == 0:
                reason += "; failed last run"
        elif info.runs_since_failure == 0:
            reason = "failed last run; covers nothing changed"
        else:
            reason = "covers nothing changed"
        ranked.append(PrioritizedTest(name=name, score=round(score, 4),
                                      changed_lines_covered=len(covered),
                                      reason=reason))
    ranked.sort(key=lambda t: (-t.score, t.name))
    return ranked


def select_subset(tests: Dict[str, TestInfo], changed_lines: Set[str],
                  budget: int) -> List[PrioritizedTest]:
    """Greedy max-coverage pick within a test-count budget.

    Repeatedly take the test that adds the most uncovered changed lines;
    break ties by score. When no remaining test adds coverage, fill the
    budget by score alone so the budget is still spent usefully.
    """
    if budget < 1:
        raise ValueError("budget must be >= 1")
    ranked = prioritize(tests, changed_lines)
    chosen: List[PrioritizedTest] = []
    remaining = {t.name: t for t in ranked}
    uncovered = set(changed_lines)
    while remaining and len(chosen) < budget:
        def key(name: str) -> Tuple[int, float, str]:
            gain = len(tests[name].covers & uncovered)
            return (-gain, -remaining[name].score, name)
        best = min(remaining, key=key)
        gain = len(tests[best].covers & uncovered)
        if gain == 0 and uncovered:
            # Nothing left adds coverage; fill by score.
            best = max(remaining, key=lambda n: (remaining[n].score, n))
        chosen.append(remaining.pop(best))
        uncovered -= tests[best].covers
        if not uncovered and len(chosen) >= budget:
            break
    return chosen
