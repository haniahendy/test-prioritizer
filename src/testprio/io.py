"""Input loaders: coverage map, history, changed-line list.

coverage.json:  {"tests": {"test_a": {"covers": ["f.py:1", "f.py:2"],
                                      "duration_s": 0.3}}}
history.json:   {"tests": {"test_a": {"runs_since_failure": 0}}}
changes.txt:    one "file:line" per line, comments with '#'.
"""

from __future__ import annotations

import json
from typing import Dict, Set

from .rank import TestInfo


def load_coverage(path: str) -> Dict[str, TestInfo]:
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    tests: Dict[str, TestInfo] = {}
    for name, record in payload.get("tests", {}).items():
        info = tests.setdefault(name, TestInfo(name=name))
        info.covers = set(record.get("covers", []))
        info.duration_s = float(record.get("duration_s", 1.0))
    return tests


def load_history(path: str, tests: Dict[str, TestInfo]) -> Dict[str, TestInfo]:
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    for name, record in payload.get("tests", {}).items():
        info = tests.setdefault(name, TestInfo(name=name))
        info.runs_since_failure = int(record.get("runs_since_failure", 10**9))
    return tests


def load_changes(path: str) -> Set[str]:
    lines: Set[str] = set()
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line and not line.startswith("#"):
                lines.add(line)
    return lines
