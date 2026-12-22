#!/usr/bin/env python3
"""Reconcile the public evidence without executing models or generated programs."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = {
    "e4b-ctx2k": ("google/gemma-4-e4b", 2048),
    "e4b-ctx12k": ("google/gemma-4-e4b", 12288),
    "26b-ctx8k": ("google/gemma-4-26b-a4b", 8192),
}
ARMS = ("bare", "dump", "selected", "oracle")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def verify(root=ROOT):
    out = root / "results"
    records = read_csv(out / "records.csv")
    summaries = read_csv(out / "summary.csv")
    receipts = json.loads((root / "evidence/run_root_hashes.json").read_text())["run_receipts"]
    expected = {(c, a) for c in CONDITIONS for a in ARMS}
    summary = {(s["condition"], s["arm"]): s for s in summaries}
    require(len(summaries) == len(expected) and set(summary) == expected,
            "Expected exactly one summary per condition and arm")
    require(len(records) == 420 and len({r["record_id"] for r in records}) == 420,
            "Expected 420 unique records")
    groups = defaultdict(list)
    tasks = {}
    for r in records:
        key = (r["condition"], r["arm"])
        require(key in expected and r["record_id"] and r["task_id"], "Invalid identifier")
        require(r["control"] in {"True", "False"} and r["status"] in {"PASS", "FAIL", "ERROR"},
                "Invalid control flag or status")
        require((r["model"], int(r["context_length"])) == CONDITIONS[key[0]], f"{key} model")
        metadata = (r["card"], r["control"])
        require(tasks.setdefault(r["task_id"], metadata) == metadata, "Task metadata changed")
        groups[key].append(r)
    require(set(groups) == expected and len(tasks) == 35, "Unmatched tasks or arms")
    require(len(receipts) == 12 and {r["run_id"] for r in records} == set(receipts),
            "Run IDs disagree with receipt index")
    totals = {}
    for condition, config in CONDITIONS.items():
        report = json.loads((out / "lift" / f"{condition}.json").read_text())
        require(set(report["results"]) == set(ARMS), f"{condition} detail coverage")
        rates = {}
        for arm in ARMS:
            key = condition, arm
            rows = groups[key]
            s, detail = summary[key], report["results"][arm]
            require((s["model"], int(s["context_length"])) == config, f"{key} summary model")
            require(len(rows) == 35 and {r["task_id"] for r in rows} == set(tasks),
                    f"{key} duplicate or missing task")
            require({r["run_id"] for r in rows} == {Path(detail["run_dir"]).name},
                    f"{key} run mismatch")
            statuses = {r["task_id"]: r["status"] for r in rows}
            require(detail["statuses"] == statuses and detail["missing"] == [], f"{key} statuses")
            counts = Counter(statuses.values())
            for name in ("fail", "error"):
                require(int(s[name]) == counts[name.upper()], f"{key} {name}")
            require(detail["error"] == counts["ERROR"], f"{key} detailed errors")
            for field in ("prompt_tokens", "completion_tokens"):
                values = [int(r[field]) for r in rows]
                require(min(values) >= 0 and int(s["max_" + field]) == max(values), f"{key} {field}")
            ms = [float(r["latency_ms"]) for r in rows]
            require(all(math.isfinite(v) and v >= 0 for v in ms)
                    and round(sum(ms) / 60000, 1) == float(s["generation_minutes"]), f"{key} time")
            for name, flag, n in (("knowledge", "False", 30), ("control", "True", 5)):
                subset = [r for r in rows if r["control"] == flag]
                require(len(subset) == n, f"{key} {name} count")
                for col, value in ((name + "_n", n), (name + "_pass", sum(
                        r["status"] == "PASS" for r in subset))):
                    require(int(s[col]) == value == detail[col], f"{key} {col}")
            cards = {r["card"] for r in rows if r["control"] == "False"}
            per_card = {c: sum(r["card"] == c and r["status"] == "PASS" for r in rows)
                        for c in cards}
            require(detail["per_card"] == per_card, f"{key} per-card counts")
            rates[arm] = 100 * int(s["knowledge_pass"]) / 30
            require(math.isclose(rates[arm], detail["knowledge_rate"]), f"{key} pass rate")
        for name, delta in report["deltas"].items():
            left, right = name.split()[0].split("_vs_")
            require(math.isclose(delta, rates[left] - rates[right], abs_tol=1e-9),
                    f"{condition} {name}")
        totals[condition] = [int(summary[condition, a]["knowledge_pass"]) for a in ARMS]
    return totals


if __name__ == "__main__":
    results = verify()
    print("PASS: 420 distinct records, 12 complete arms and 35 matched tasks per arm.")
    for condition, counts in results.items():
        print(f"{condition}: bare/dump/selected/oracle={counts}/30")
    print("This recomputes published results. The original programs and private archives are outside this check.")
