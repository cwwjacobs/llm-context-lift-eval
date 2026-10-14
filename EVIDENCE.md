# Evidence, audit boundary and rights

The source experiment ran October 11-12, 2026; a read-only evidence audit was performed October 13.

### Public evidence

- `results/records.csv`: 420 attempt metadata rows with model, task, condition, status, token use and latency.
- `results/summary.csv`: 12 result aggregates.
- `results/lift/*.json`: detailed category/task outcomes for three sweeps.
- `evidence/run_root_hashes.json`: 12 archived source-run verification root hashes and original source-release manifest identifier.
- `scripts/verify_results.py`: pure-stdlib aggregation verification.

### Privately retained source evidence

The original GTDataworks/Assay workspace retains the exact prompts, frontier-authored Cards, model-generated raw response JSON, generated code, task tests, execution artifacts, run evidence and receipts. The proprietary parent workspace, secret environment files, full code corpus and unpublished oracle tests are **not** part of this public subset.

### What was independently checked

- Original source-release manifest: 43 expected files, 43 hash matches.
- Original run receipts: 12 reports of PASS, matching manifest root hashes.
- Source result entries: 420 attempts, 12 arms, 35 matched task IDs per arm.
- Recomputed PASS/FAIL/ERROR aggregates and measured lift.

### What was not independently checked

- Fresh re-execution of 420 generated Python programs.
- Immutable pre-run preregistration.
- External replication, model safety, production security isolation or monetary savings.

The original protocol was preserved, but its unaltered state before model execution has not been independently established. No license to reuse or redistribute the unpublished study materials is granted. The public summary is for portfolio review.
