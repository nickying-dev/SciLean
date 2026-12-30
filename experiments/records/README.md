# SciLean | Paired comparison of direct generation and search

The reference folder contains the original tactic and fixed-draft ablations
and the comparisons among B, H and S. The direct folder adds A. B tries
preliminary tactics and may supply a bounded excerpt of earlier declarations
to the generator. A shows the generator the statement alone, with no such
attempt or additional context. Each A record accounts for a single completion.
There are 9,000 A records and 27,000 B/H/S records. The reference and direct
folders include identical copies of the latter for convenience.

Use Python 3.12 and NumPy 2.3.5. From the root of this archive run

    cd reference
    python -B verify.py
    cd ..
    python -B direct/compare_as.py --a direct/results/interactive_A.csv --out replay

Choose an output directory that does not yet exist. Compare the CSVs in
replay/ with direct/results/. The latter are the records and estimates used
in the paper. Direct results contain paired intervals for S minus A, with the
two runs kept together and the same sampled groups across generators for
the macro rows. A was run separately and did not enter the B/H/S order
rotation. Do not interpret time differences with A as a matched timing study.
All costs include failures. A negative percentage saving means higher cost
for S. The original_599 subset omits 401 targets used during development.

The Goedel run resumed after 17 complete batches. We verified the checksums
of all 102 retained files and repeated the interrupted batch in full. In
addition to the existing handling of a failed linarith check, the isolated
checker can record a negative verdict on exit code 1 with both "simp_all
made no progress" and "incomplete proof" when the only environment marker
is "PANIC at". This rule cannot certify a proof. Only the final, verified
records are included, exactly one per statement, round and generator for A.

These files reproduce the statistics from audited outcomes. They do not
include the generators or Lean environments and do not recheck the proofs.
