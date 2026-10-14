#!/usr/bin/env python3
"""Recompute published context-lift aggregates from record-level CSV evidence.
No model calls are made. This verifies published CSV consistency, not original model execution.
"""
import collections
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
records = list(csv.DictReader((ROOT / "results/records.csv").open(newline="")))
summary = list(csv.DictReader((ROOT / "results/summary.csv").open(newline="")))
assert len(records) == 420, f"Expected 420 model records; got {len(records)}"
assert len(summary) == 12, f"Expected 12 arms; got {len(summary)}"
conditions = ("e4b-ctx2k", "e4b-ctx12k", "26b-ctx8k")
arms = ("bare", "dump", "selected", "oracle")
by_arm = collections.defaultdict(list)
for record in records:
    assert record["condition"] in conditions and record["arm"] in arms
    assert record["status"] in ("PASS", "FAIL", "ERROR")
    by_arm[(record["condition"], record["arm"])].append(record)
assert len(by_arm) == 12
expected_unique_ids = None
calc = {}
for (condition, arm), rows in sorted(by_arm.items()):
    ids = [r["task_id"] for r in rows]
    assert len(rows) == len(set(ids)) == 35, (condition, arm, "count/duplicates")
    if expected_unique_ids is None:
        expected_unique_ids = set(ids)
    assert set(ids) == expected_unique_ids
    knowledge = [r for r in rows if r["control"].lower() == "false"]
    control = [r for r in rows if r["control"].lower() == "true"]
    assert len(knowledge) == 30 and len(control) == 5
    counts = collections.Counter(r["status"] for r in rows)
    calc[(condition, arm)] = {
        "knowledge_pass": sum(r["status"] == "PASS" for r in knowledge),
        "control_pass": sum(r["status"] == "PASS" for r in control),
        "fail": counts["FAIL"],
        "error": counts["ERROR"],
    }
for row in summary:
    key = (row["condition"], row["arm"])
    assert key in calc
    for col in ("knowledge_pass", "control_pass", "fail", "error"):
        assert int(row[col]) == calc[key][col], (key, col, row[col], calc[key][col])
print("PASS: 420 records, 12 arms, 35 matched task IDs per arm, all counts consistent.")
for condition in conditions:
    k = [calc[(condition, arm)]["knowledge_pass"] for arm in arms]
    print(f"{condition}: bare/dump/selected/oracle={k}/30; "
          f"selected - bare={(k[2]-k[0])/30*100:.1f} pp; "
          f"selected - dump={(k[2]-k[1])/30*100:.1f} pp")
print("NOTE: A record-level CSV integrity check does not independently rerun 420 code samples.")
