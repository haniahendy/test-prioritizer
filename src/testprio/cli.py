"""Command line entry point."""

from __future__ import annotations

import argparse
import json
import sys

from .io import load_changes, load_coverage, load_history
from .rank import prioritize, select_subset


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="testprio",
        description="Rank tests against a change set.")
    parser.add_argument("--coverage", required=True, help="coverage.json")
    parser.add_argument("--history", required=True, help="history.json")
    parser.add_argument("--changes", required=True, help="changed lines file")
    parser.add_argument("--budget", type=int, default=None,
                        help="greedily pick at most N tests")
    args = parser.parse_args(argv)

    tests = load_coverage(args.coverage)
    tests = load_history(args.history, tests)
    changed = load_changes(args.changes)

    if args.budget is not None:
        picked = select_subset(tests, changed, args.budget)
        print(json.dumps({
            "budget": args.budget,
            "changed_lines": len(changed),
            "covered_changed_lines": len(changed & set().union(
                *(tests[t.name].covers for t in picked)) if picked else 0),
            "selected": [{"name": t.name, "score": t.score,
                          "reason": t.reason} for t in picked],
        }, indent=2))
    else:
        ranked = prioritize(tests, changed)
        print(json.dumps([
            {"name": t.name, "score": t.score,
             "changed_lines_covered": t.changed_lines_covered,
             "reason": t.reason} for t in ranked], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
