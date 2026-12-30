# SciLean statistical replication

The archive contains the audited outcome records, compact development graphs and analysis code for the main comparisons. It supports CPU-only statistical replication. Once NumPy is available, the checks run offline.

## Quick start

Extract the ZIP and open a terminal in the directory containing this file. Use Python 3.12 with NumPy 2.3.5. In a clean Python environment, install the dependency once with `python -m pip install -r requirements.txt`. Then run

```sh
python -B reproduce.py
```

Keep assertions enabled. Each run creates a fresh `replay-*` directory beside this file. To specify a different destination, run `python -B reproduce.py --out my-results` with a new directory name. The script leaves the archived inputs untouched. A failed check returns a nonzero exit status.

Open `main.csv` in the new directory. The expected solve rates and paired 95% intervals are

| Evaluation set | A (%) | B (%) | H (%) | S (%) | S minus A (pp) |
|---|---:|---:|---:|---:|---:|
| Original, 1,000 statements | 6.80 | 22.17 | 23.90 | 24.92 | +18.12 [15.41, 20.94] |
| Transfer, 500 statements | 35.20 | 59.20 | 60.87 | 60.93 | +25.73 [22.56, 29.18] |

A requests a single draft from the masked statement. B tries preliminary tactics and can request one contextual draft. H retrieves with Lean feedback. S keeps a fixed list of local lemmas. Each rate pools two rounds within each generator, then averages the three generators equally. The last three columns of `main.csv` give percentage savings for S relative to H, including failed attempts. Elapsed time is allocated from batches. A ran separately.

## What the command checks

| Script under `records/` | Inputs and outputs |
|---|---|
| `reference/verify.py` | Recomputes development counts from 1,999 graphs, checks 16,000 tactic outcomes and reconstructs fixed-draft totals from 4,734 shared drafts. Checks B/H/S rates, costs and paired S versus H estimates from 27,000 rows. |
| `reference/check_coverage.py` | Runs on copies in `coverage/`. Rebuilds and compares the three coverage tables, including the 599-statement subset. Checks all 48 fixed-draft totals. |
| `direct/records47.py` and `direct/compare_as.py` | Validate the roster and complete pairing with 9,000 A rows. Rebuild and compare all six archived A files under `S-A/`. Reuse the same paired estimator for `S-B/` and `S-H/`. The S versus H estimates are checked against the archived contrasts. |

The wrapper checks `SHA256SUMS.txt` before analysis. The two copies of `interactive.csv` are identical and counted once. The 34 original files are preserved under `records/`. See `records/reference/README.md` for the column definitions and resampling scheme. Its standalone coverage command writes tables beside the script, so use the wrapper above to preserve the originals.

Use `by-generator-and-mean.csv` for all three generators and the exploratory subset excluding 401 statements used directly in development. Within each comparison folder, `contrasts.csv` reports S minus the baseline in percentage points for solve rates and S divided by the baseline for costs. Intervals use 10,000 paired draws of whole directories or papers. In each macro draw the three generators share the same sampled groups. Fixed-draft accounting uses the original acceptance rule. The interactive results use the dependency audit.

## Sensitivity to benchmark composition

The wrapper also regenerates `exclusions.csv`. The four binary indicators in `sensitivity/flags.csv` mark prior use in development, a source-review flag, a dependency in the statement and a dependency in the reference proof. They were extracted by target ID from the same membership table in all three generator reports. A value of 1 excludes that target in the corresponding analysis. The flags overlap. The last panel excludes their union. The five subsets retain 599, 934, 961, 804 and 433 targets. For each subset, both rounds and both policies stay together within each resampled directory. All 15 S minus H estimates and intervals are compared with `sensitivity/exclusions.csv`, a compact extract of the original reports.

## Scope and optional refit

With PyTorch installed separately, run `python -B records/reference/refit.py` to refit the two small selectors on the CPU. This optional script prints validation counts against the reference values. Results may vary across platforms. The main check does not require PyTorch.

These records support recomputation of the reported main statistics from recorded outcomes. They omit model weights, the full Lean projects and the complete proof traces. The scripts do not rerun generation or recheck proofs in Lean. The exclusion analysis uses recorded flags without reclassifying source declarations.
