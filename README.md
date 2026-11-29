# test-prioritizer

Change-aware test prioritization. Given which lines changed, which tests
cover them, and each test's recent failure history and duration, rank
the suite so the tests most likely to catch the change run first - and
greedily pick a subset when CI time only buys a few.

Pure Python 3.10+, zero dependencies.

## Usage

```bash
PYTHONPATH=src python3 -m testprio.cli \
    --coverage coverage.json --history history.json \
    --changes changes.txt --budget 2
```

```json
{
  "budget": 2, "changed_lines": 2, "covered_changed_lines": 2,
  "selected": [
    {"name": "test_signup", "score": 19.95, "reason": "covers 2 changed line(s)"},
    {"name": "test_login", "score": 34.975, "reason": "covers 1 changed line(s); failed last run"}
  ]
}
```

Inputs are plain files (`coverage.json`, `history.json`, one
`file:line` per row in changes.txt) so any coverage tool that can emit a
test-to-lines map can feed it. Scoring: changed-line coverage dominates,
last-run failures get a recency bonus that halves per passing run since,
durations cost a small penalty. `--budget N` switches to greedy
max-coverage selection; ties break deterministically by name.

## Honest limits

- Garbage coverage map, garbage ranking: if tests are not mapped to the
  lines they exercise, every test scores on failure history alone.
- History is only as deep as what you record; `runs_since_failure` is a
  proxy for flakiness/relevance, not a measured probability.
- It optimizes *detection order*, not fault localization, and knows
  nothing about which tests are slow for environmental reasons.
- Greedy subset selection is near-optimal for coverage but not provably
  minimal; redundant high-score tests can crowd out a diverse one.
- Line granularity assumes coverage maps track lines; symbol- or
  file-level maps still work, just coarser.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

9 tests: coverer-first ranking, recency decay, deterministic ties,
greedy distinct-line coverage, budget enforcement, no-coverage fill
behavior, input validation.
