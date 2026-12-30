"""Rebuild the main SciLean comparisons without modifying the archived records."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parent
DIRECT = ROOT / "records" / "direct"
REFERENCE = ROOT / "records" / "reference"
SAVINGS = ("tokens_per_target", "tokens_per_success", "wall_per_success")
COVERAGE = ("paired-coverage.csv", "changed-targets.csv", "fixed-draft-coverage.csv")


def check_manifest():
    # Look up known files locally. Never interpret manifest lines as arbitrary paths.
    listed = {}
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in listed or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Malformed or duplicate checksum for " + name)
        listed[name] = digest
    files = [ROOT / name for name in ("README.md", "reproduce.py", "requirements.txt")]
    files.extend(ROOT / "sensitivity" / name for name in ("flags.csv", "exclusions.csv"))
    files.extend(p for p in (ROOT / "records").rglob("*")
                 if p.is_file() and p.suffix in {".md", ".py", ".csv", ".gz", ".json"})
    actual = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in files}
    mismatch = [n for n in listed.keys() | actual.keys() if listed.get(n) != actual.get(n)]
    if mismatch or len(actual) != 39:
        raise ValueError("Checksum or file count mismatch. Check " + ", ".join(sorted(mismatch)))
    if (REFERENCE / "interactive.csv").read_bytes() != (DIRECT / "interactive.csv").read_bytes():
        raise ValueError("The two copies of interactive.csv differ")
    print("All 39 file digests match. The shared B/H/S records are identical.", flush=True)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compare(x, y, label):
    # Require exact keys, counts and random seeds. Allow floating-point roundoff.
    if str(x) == str(y):
        return
    try:
        if not re.fullmatch(r"-?\d+", str(y)) and math.isclose(
                float(x), float(y), rel_tol=1e-10, abs_tol=1e-9):
            return
    except (TypeError, ValueError):
        pass
    raise ValueError(f"{label} differs. Computed {x!r}, expected {y!r}")


def compare_csv(new, archived):
    out, old = read_csv(new), read_csv(archived)
    if len(out) != len(old) or not old or list(out[0]) != list(old[0]):
        raise ValueError(f"Table shape or columns differ for {archived.name}")
    for i, (x, y) in enumerate(zip(out, old), 2):
        for column, wanted in y.items():
            compare(x[column], wanted, f"{archived.name}, row {i}, {column}")
    print(f"Matched {archived.name} ({len(old):,} rows)")


def audit_reference(out):
    subprocess.run([sys.executable, "-B", str(REFERENCE / "verify.py")], check=True)
    # The standalone coverage script writes next to its own file.
    # Run it on copies of its five inputs in an otherwise empty directory.
    work = out / "coverage"
    work.mkdir()
    for name in ("check_coverage.py", "symbolic.csv", "interactive.csv", "symbolic_paired.csv",
                 "fixed_drafts.csv", "fixed_all.csv"):
        shutil.copyfile(REFERENCE / name, work / name)
    subprocess.run([sys.executable, "-B", str(work / "check_coverage.py")], check=True)
    for name in COVERAGE:
        compare_csv(work / name, REFERENCE / name)


def sensitivity(out, paired, roster, data):
    """Rebuild the five overlapping benchmark exclusions from the four binary flags."""
    import numpy as np

    directory = ROOT / "sensitivity"
    fields = ("prior", "source_review", "statement", "reference_proof")
    rows = read_csv(directory / "flags.csv")
    flags = {r["id"]: {f for f in fields if r[f] == "1"} for r in rows}
    expected = {tid for co, tid in roster if co == "original"}
    if len(rows) != len(expected) or flags.keys() != expected:
        raise ValueError("Unexpected benchmark targets in flags.csv")
    for row in rows:
        if (any(row[f] not in ("0", "1") for f in fields) or
                row["prior"] != roster["original", row["id"]]["prior"]):
            raise ValueError("Inconsistent exclusion flag for " + row["id"])
    values = []
    for flag in (*fields, "any"):
        ids = sorted(tid for tid, marks in flags.items()
                     if not (marks if flag == "any" else flag in marks))
        matrix, _ = paired.block_totals(data, roster, "original", ids, "H")
        k = len(matrix)
        population = "all-" + paired.digest(ids)
        for j, model in enumerate(paired.MODELS):
            seed = int(paired.digest([41027, model, "original", population])[:16], 16)
            rng = np.random.Generator(np.random.PCG64(seed))
            draws = rng.multinomial(k, np.full(k, 1 / k), size=paired.DRAWS)
            point = paired.effects(matrix[:, j, :].sum(axis=0))[0]
            lower, upper, n = paired.interval(paired.effects(draws @ matrix[:, j, :])[:, 0])
            values.append(dict(excluded=flag, model=model, targets=len(ids), blocks=k,
                               S_minus_H_pp=point, low=lower, high=upper, valid_boot=n))
    write_csv(out / "exclusions.csv", values)
    compare_csv(out / "exclusions.csv", directory / "exclusions.csv")


def paired_results(out):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(DIRECT))
    import compare_as as paired

    args = SimpleNamespace(reference=DIRECT / "interactive.csv",
                           a=DIRECT / "results" / "interactive_A.csv")
    roster, data, sources = paired.load_inputs(args)
    sensitivity(out, paired, roster, data)
    tables = {arm: paired.analyze(data, roster, arm) for arm in "ABH"}
    # Reuse the archived implementation for every comparison with S.
    paired.write_outputs(out / "S-A", tables["A"], sources, data, "A")
    for name in ("interactive_A", "paired", "by_model", "macro", "contrasts",
                 "interactive_summary"):
        compare_csv(out / "S-A" / (name + ".csv"), DIRECT / "results" / (name + ".csv"))
    for arm in "BH":
        folder = out / ("S-" + arm)
        folder.mkdir()
        for name, rows in tables[arm].items():
            write_csv(folder / (name + ".csv"), rows)
    h = {(x["cohort"], x["model"], x["metric"]): x for x in tables["H"]["contrasts"]}
    for row in read_csv(REFERENCE / "contrasts.csv"):
        key = row["cohort"], row["model"], row["metric"]
        for field in ("estimate", "low", "high"):
            compare(h[key][field], row[field], f"S-H {key} {field}")
    return tables


def summary(out, tables):
    means = {row["cohort"]: row for row in read_csv(REFERENCE / "macro.csv")}
    indexed = {arm: {(r["cohort"], r["model"]): r
                     for r in t["by_model"] + t["macro"]} for arm, t in tables.items()}
    results = []
    for key, direct in indexed["A"].items():
        cohort, model = key
        b, h = indexed["B"][key], indexed["H"][key]
        for control in (b, h):
            compare(control["S"], direct["S"], f"S rate {key}")
        row = dict(cohort=cohort, model=model, targets=direct["targets"],
                   A=direct["A"], B=b["B"], H=h["H"], S=direct["S"],
                   S_minus_A_pp=direct["delta"], low=direct["low"], high=direct["high"],
                   S_minus_H_pp=h["delta"])
        row.update({"saving_vs_H_pct_" + name: h[name] for name in SAVINGS})
        if model == "macro" and cohort in means:
            for field in ("B", "H", "S"):
                compare(row[field], means[cohort][field], f"{cohort} {field}")
            for field in ("delta", *SAVINGS):
                compare(h[field], means[cohort][field], f"{cohort} {field}")
        results.append(row)
    write_csv(out / "by-generator-and-mean.csv", results)
    main = [r for r in results if r["model"] == "macro" and r["cohort"] in means]
    write_csv(out / "main.csv", main)
    print("\nSolve rates (%) and paired S minus A differences (percentage points)")
    print("Cohort           A       B       H       S       Difference [95% interval]")
    for line in main:
        rates = " ".join(f"{line[arm]:7.2f}" for arm in "ABHS")
        print(f"{line['cohort']:<11}{rates}       {line['S_minus_A_pp']:+.2f} "
              f"[{line['low']:.2f}, {line['high']:.2f}]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New directory for results (must not exist)")
    args = parser.parse_args()
    if not __debug__:
        raise ValueError("Run with assertions enabled. Omit -O and unset PYTHONOPTIMIZE.")
    check_manifest()
    import numpy as np
    print("Python", sys.version.split()[0], "NumPy", np.__version__, flush=True)
    if args.out is None:
        out = Path(tempfile.mkdtemp(prefix="replay-", dir=ROOT))
    else:
        out = args.out.resolve()
        if (ROOT / "records") in out.parents or out == ROOT / "records":
            raise ValueError("Choose an output directory outside records/")
        out.mkdir(parents=True, exist_ok=False)
    print("Writing results to", out, flush=True)
    audit_reference(out)
    tables = paired_results(out)
    summary(out, tables)
    print("\nAll checks passed. Read", out / "main.csv")


if __name__ == "__main__":
    try:
        main()
    except (ImportError, OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Reproduction failed. {error}")
