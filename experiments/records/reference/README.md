# SciLean | Reproducing the main statistical comparisons

Extract the archive into one directory. From that directory run

    python verify.py

The statistics require Python and NumPy only. Tested with NumPy 2.3.5.
Use normal Python assertions (omit the -O flag). No network or GPU is needed.
The script checks the incidence counts, tactic-only comparisons, fixed-draft
accounting, paired interactive contrasts and macro averages from compact records.
This is a statistical replication package. It contains neither the three
generators nor the full Lean project. It does not recheck the formal proofs.

## Inputs and units

* graphs.jsonl.gz contains one deidentified development instance per line.
  Each record has [paper index, number of earlier declarations, target constant
  IDs, candidate rows]. A row gives position, number of recorded inputs, header
  length, equivalence indicator, citation label and constant IDs. Constant IDs
  are local to the graph. The first 11 of 107 paper groups are validation data.
  Two training targets have empty lists. They count towards development
  incidence summaries but contribute no loss.
* symbolic.csv contains the original and strictly audited binary outcomes for
  each of 1,000 targets in two runs and eight arms. A0 is preliminary tactics,
  A1 adds the tactics with an empty list, A2 uses a random list, A3 uses lexical
  retrieval and recency, A4/A5 rank with the MLP without/with coverage, and
  A6/A7 rank with the GNN without/with coverage. In symbolic_paired.csv the
  direction is right minus left. The mean comparison pools the two fits.
  t0669.json records the shared proof script, occurrences and removal diagnostic
  used in the discussion. The stripped status concerns the edited script only.
* fixed_drafts.csv stores the shared drafts as success flags and logical costs
  for the 789 targets remaining per generator and run. Combine by target and
  run with the original column in symbolic.csv. A symbolic success costs zero
  generator tokens. The 4,734 rows suffice to reconstruct the 48,000 arm
  outcomes. The count is input plus output, regardless of draft success.
  Fixed-draft results use the original checks, never the interactive audit.
* interactive.csv contains 27,000 target-by-round-by-policy records. IDs must
  be read within cohort. B allows one draft, H reconstructs the retrieval
  policy with Lean feedback and S keeps a fixed local list. The generators
  are deepseek, goedel and qwen35. Success requires the dependency audit.
  Costs are unpadded input and output tokens and allocated elapsed seconds
  (wall). Time is allocated from batches and is not individual latency.
  prior=1 marks the 401 original statements used directly during development.
  The field is empty on transfer. The draft count includes failed calls.
* interactive_summary.csv gives rates in percent and absolute costs.
  contrasts.csv uses S minus H in percentage points for solve_pp, S/H for
  costs. In by_model.csv and macro.csv the last three columns are percentage
  savings, 100 times one minus the corresponding S/H ratio. In each cell the
  unit cost divides all costs by all successes in two rounds. Each generator
  has equal weight in a macro mean. Original and transfer are kept separate.
  draft_counts.csv reports draft counts and input/output tokens per draft.

## Uncertainty

The paired percentile intervals use 10,000 draws of whole directory groups
(63 on the original benchmark) or papers (33 on transfer) with replacement.
All procedures and both rounds remain together for every sampled target.
Blocks are integer ranks of the original sorted block labels. A separate PCG64
stream is used per generator, cohort and subset for the interactive analysis.
The reference seed is 41027. The audited symbolic analysis uses shared draws
with seed 20261218. Intervals are pointwise. For a ratio interval [l,u] the
percentage saving interval is [100(1-u),100(1-l)]. The 599-target analysis
concerns the solve-rate difference after excluding prior=1. No equivalence
or noninferiority margin was defined.

## Optional selector refit

    python refit.py

This additional script uses PyTorch on the CPU and the anonymised development
graphs. It reconstructs the two small selectors, using the same order of batches
for the MLP and GNN. It reports the reference validation counts as a cross-check.
The graph code is in selector.py. Numerical results may vary with the software
and hardware. Only verify.py is required for the statistical audit.
 
## Coverage contrasts for the preprint

Run python check_coverage.py from the unpacked directory after verify.py.
It reproduces the audited tactic comparisons and adds an exploratory exclusion of the
401 targets used during development, using the same directory bootstrap and seed.
It also verifies all 48 original-rule fixed-draft totals from statement-level files.
The exact sign-flip diagnostic assumes independent sign exchangeability by directory.
The two fits and two encoders are paired, not independent replications.

- paired-coverage.csv gives counts, pointwise intervals and the sign-flip diagnostic.
- changed-targets.csv identifies discordant targets by fit and encoder.
- fixed-draft-coverage.csv pools two runs per model, with input and output tokens.
