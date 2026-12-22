# Technical case study: Context Lift v0

**Research direction:** Corey Jacobs. **Experimental Card authoring and implementation:** Fable (Claude), under Corey's direction. **Experiment dates:** October 11-12, 2026.

## Research question

Can a frontier model create compact, reusable technical Cards that help a lower-cost, smaller-context coding model implement unfamiliar programming rules, without invoking the frontier model for every coding task?

This study directly measures coding correctness and context selection. It does **not** yet measure frontier Card-authoring cost, reuse frequency or amortized dollars per solved task.

## Method

Fable authored 10 technical-rule Cards, 10 distractor Cards, 30 specialized Python coding tasks (three per rule), and 5 ordinary coding controls. The bare task prompts provided signatures and required outputs but withheld the specialized rules. Cards could be retrieved using the Cards and Decks selector.

Four arms were tested against the **same task IDs and acceptance tests** within each sweep:

1. **Bare:** Task prompt without rule Cards.
2. **Dump:** Entire deck in declared order, truncated if it exceeded the budget.
3. **Selected:** Search-ranked Cards packed into an approximately 700-token budget.
4. **Oracle:** The reference rule Card supplied directly.

The 35-task suite was graded with real executable Python assertions. Models ran locally through LM Studio, with temperature zero and one attempt per task per arm. PASS, FAIL and ERROR outcomes and the raw model responses were archived.

Prior to live model execution, constructed reference implementations passed 35/35 sanity tests; a deliberately naive reference failed all 30 knowledge tests and passed all 5 controls. Those authored sanity checks were not included in the 420 live attempts.

## Observed results

| Local model / context | Bare | Dump | Selected | Oracle | Selected - bare | Selected - dump |
|---|---:|---:|---:|---:|---:|---:|
| Gemma 4 E4B, 2,048 | 3/30 | 5/30 | 19/30 | 23/30 | **+53.3 pp** | **+46.7 pp** |
| Gemma 4 E4B, 12,288 | 2/30 | 21/30 | 21/30 | 24/30 | **+63.3 pp** | 0.0 pp |
| Gemma 4 26B A4B, 8,192 | 3/30 | 24/30 | 26/30 | 26/30 | **+76.7 pp** | +6.7 pp |

The experiment reported a **6.33x ratio of selected-to-bare pass rates** in the most constrained window, from 3/30 to 19/30. This is not a claim of increased intrinsic intelligence or weight-based learning.

**Negative result:** When the full deck fit into context, selected Cards did not maintain a significant advantage over a full-document dump by the experiment's original secondary threshold. The originally recorded thresholds passed in the 2k sweep but did not pass selected-versus-dump in the later two sweeps.

## Specific improvements

- **Identifier parsing/creation:** 0/3 without context to 3/3 selected. Specialized prefix, slug-length and legacy-alias rules were correctly implemented.
- **Trust ranking:** 0/3 to 2/3. Without context the model invented ordering rules; with context it correctly applied the required label precedence.
- **Token budgeting:** 0/3 to 2/3 using documented cost overhead and stopping behavior.
- **Validation defaults:** 0/3 to 2/3.
- **Receipt status and ID rules:** 0/3 to 2/3.
- **Runtime compatibility:** 1/3 to 3/3.
- **Exact packet formatting:** still 0/3 in the small-model 2k condition, even with the oracle Card.
- **General coding control:** One previously passed palindrome implementation failed with additional Cards, documenting a context-overhead regression.

Compared with the bare prompt, the selected arm produced **16 additional knowledge-task passes**. Fifteen moved from FAIL to PASS and one from ERROR to PASS. The three original passes were retained.

## Failure analysis

The experiment separated *retrieval errors* (correct Card not selected: 3 of 30), *knowledge absence*, *precision failures despite correct Cards*, *output truncation* and *unrelated-context regressions*. A later offline improvement to lexical Card search raised correct Card inclusion from 27/30 to 30/30. **That offline search check is not an additional live-model evaluation** and is not included in the lift totals.

## Verification and boundaries

On October 13, the saved source release's **43 enumerated files** were SHA-256 checked without modification; all matched. The original **12 per-arm verification receipts** reported PASS and matched archived root hashes. Status fields from **420 raw record entries** were independently aggregated and reconciled against the original 12 results.

The public repository includes the 420 outcome-metadata rows and a stdlib verification script. It does **not** publish the full raw response archive, task-assertion harness or proprietary factory code, and the 420 generated programs were not freshly re-executed during the public audit.

**Limitations:** Synthetic authored rules, one 35-task bank, single attempts, no external replication or uncertainty intervals. Temperature-zero output changed across model reloads. The 26B oracle arm was rerun after resource pressure interrupted an earlier attempt. Some packet-format tasks included implicit worked examples. An independent immutable pre-run protocol timestamp has not been established. No safety jailbreak score, economic savings estimate or generalized coding benchmark result is claimed.

## Next research step

Have a frontier author generate Cards for previously unseen, independently specified tasks without access to hidden grading tests. Evaluate multiple lower-cost models, repeat each condition, fix actual token budgets and measure **total cost per correct implementation**, including Card authoring amortized over reuse. This would directly test the economic hypothesis motivated by Context Lift v0.

See [EVIDENCE.md](EVIDENCE.md) and [results/records.csv](results/records.csv) for the verification scope.
