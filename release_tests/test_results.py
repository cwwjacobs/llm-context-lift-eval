import csv
import json
import shutil

import pytest

from scripts.verify_results import ROOT, verify


@pytest.fixture
def release(tmp_path):
    for folder in ("results", "evidence"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def test_public_comparisons():
    results = verify()
    assert results["e4b-ctx2k"] == [3, 5, 19, 23]
    assert results["e4b-ctx12k"] == [2, 21, 21, 24]
    assert results["26b-ctx8k"] == [3, 24, 26, 26]


@pytest.mark.parametrize("file,field,value", [
    ("summary", None, None), ("summary", "generation_minutes", "0"),
    ("records", "record_id", None), ("records", "control", "maybe"),
    ("records", "task_id", "unknown"), ("records", "run_id", "missing"),
    ("records", "status", "PASS"), ("records", "latency_ms", "-1"),
])
def test_inconsistent_csv_fails(release, file, field, value):
    path = release / "results" / (file + ".csv")
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if field is None:
        rows[-1] = rows[0]
    else:
        rows[0][field] = value or rows[-1][field]
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError):
        verify(release)


def test_false_detail_fails(release):
    path = release / "results/lift/e4b-ctx2k.json"
    data = json.loads(path.read_text())
    data["results"]["bare"]["statuses"]["ids-parse"] = "PASS"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="statuses"):
        verify(release)
