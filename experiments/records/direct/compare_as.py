"""Offline paired comparison of S with the independently audited single-draft arm A."""
import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np
from records47 import FIELDS, HERE, MODELS, load_inputs, require, sha

DRAWS = 10000
METRICS = ("solve_pp", "tokens_per_target", "tokens_per_success", "wall_per_success")
POPULATIONS = (("original", "original", 1000, 63), ("transfer", "transfer", 500, 33),
               ("original_599", "original", 599, 45))


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def interval(values):
    valid = int(np.isfinite(values).sum())
    if valid != DRAWS:
        return None, None, valid
    lo, hi = np.quantile(values, (0.025, 0.975), method="linear")
    return float(lo), float(hi), valid


def safe_div(x, y):
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.asarray(x, dtype=float) / y
    return np.where(np.isfinite(ratio), ratio, np.nan)


def number(x):
    return float(x) if np.isfinite(x) else None


def effects(array):
    """Last dimension contains N, baseline solves/tokens/seconds and S equivalents."""
    n, a, ta, wa, s, ts, ws = np.moveaxis(array, -1, 0)
    return np.stack((100 * (s - a) / n, safe_div(ts, ta),
                     safe_div(safe_div(ts, s), safe_div(ta, a)),
                     safe_div(safe_div(ws, s), safe_div(wa, a))), axis=-1)


def block_totals(data, roster, co, ids, base):
    blocks = sorted({int(roster[co, tid]["block"]) for tid in ids})
    ranks = {b: i for i, b in enumerate(blocks)}
    matrix = np.zeros((len(blocks), len(MODELS), 7))
    pairs = np.zeros((len(MODELS), 2, 4), dtype=int)
    for tid in ids:
        i = ranks[int(roster[co, tid]["block"])]
        for j, model in enumerate(MODELS):
            for run in "12":
                key = co, model, tid, run
                a, s = data[base][key], data["S"][key]
                av, sv = int(a["success"]), int(s["success"])
                matrix[i, j] += (1, av, int(a["tokens_in"]) + int(a["tokens_out"]),
                                 float(a["wall"]), sv, int(s["tokens_in"]) + int(s["tokens_out"]),
                                 float(s["wall"]))
                pairs[j, int(run) - 1, 2 * sv + av] += 1
    return matrix, pairs


def analyze(data, roster, base):
    tables = {name: [] for name in ("interactive_summary", "paired", "contrasts", "by_model", "macro")}
    for pop, co, n, k in POPULATIONS:
        ids = sorted(tid for (c, tid), r in roster.items()
                     if c == co and (pop == co or r["prior"] == "0"))
        matrix, pairs = block_totals(data, roster, co, ids, base)
        require((len(ids), len(matrix)) == (n, k), f"Unexpected cohort size {pop}")
        summed = matrix.sum(axis=0)
        require(np.all(summed[:, 0] == 2 * n), f"Incomplete pairing {pop}")
        # Preserve the published model-specific streams. For the additional macro
        # interval use identical paper draws across all generators in a replicate.
        population = "all" if pop == co else "all-" + digest(ids)
        for j, model in enumerate((*MODELS, "macro")):
            key = dict(cohort=pop, model=model)
            seed = int(digest([41027, model, co, population])[:16], 16)
            rng = np.random.Generator(np.random.PCG64(seed))
            w = rng.multinomial(k, np.full(k, 1 / k), size=DRAWS)
            if model == "macro":
                boot = (w @ matrix.reshape(k, -1)).reshape(DRAWS, len(MODELS), 7)
                pt = effects(summed).mean(axis=0)
                rep = effects(boot).mean(axis=1)
                rates = (100 * summed[:, (1, 4)] / (2 * n)).mean(axis=0)
            else:
                total = summed[j]
                rates = 100 * total[[1, 4]] / (2 * n)
                pt, rep = effects(total), effects(w @ matrix[:, j, :])
                for idx, arm in enumerate((base, "S")):
                    solves, tokens, wall = total[1+3*idx:4+3*idx]
                    tables["interactive_summary"].append(dict(
                        **key, arm=arm, targets=n, trials=2*n, successes=int(solves),
                        solve_pct=rates[idx], total_tokens=int(tokens), total_wall=wall,
                        tokens_per_target=tokens/(2*n), tokens_per_success=number(safe_div(tokens, solves)),
                        wall_per_success=number(safe_div(wall, solves))))
                for run, counts in zip(("1", "2", "pooled"), (*pairs[j], pairs[j].sum(axis=0))):
                    neither, a_only, s_only, both = map(int, counts)
                    tables["paired"].append(dict(
                        **key, run=run, pairs=int(counts.sum()), both=both, neither=neither,
                        **{base+"_only": a_only, "S_only": s_only},
                        delta=100 * (s_only-a_only) / counts.sum()))
                require(abs(tables["paired"][-1]["delta"] - pt[0]) < 1e-10,
                        f"Inconsistent discordance counts {key}")
            summary = dict(**key, targets=n, blocks=k, **{base: rates[0], "S": rates[1]}, delta=pt[0])
            for i, metric in enumerate(METRICS):
                lo, hi, valid = interval(rep[:, i])
                item = dict(**key, metric=metric, estimate=number(pt[i]), low=lo, high=hi,
                            valid_boot=valid, seed=seed, saving_pct=None, saving_low=None, saving_high=None)
                if i:
                    item["saving_pct"] = number(100 * (1 - pt[i]))
                    if lo is not None:
                        item.update(saving_low=100 * (1 - hi), saving_high=100 * (1 - lo))
                    summary[metric] = item["saving_pct"]
                else:
                    summary.update(low=lo, high=hi)
                tables["contrasts"].append(item)
            tables["macro" if model == "macro" else "by_model"].append(summary)
    return tables


def pretty(x):
    return "NA" if x is None else f"{x:.2f}"


def report(tables, base):
    lines = [f"# Paired results for S and {base}", "",
             f"Rates in %. Difference in percentage points (S minus {base}). "
             f"Cost savings in % relative to {base}, with all failed attempts charged.",
             "Pointwise 95% paired block intervals. Macro rows give all three generators equal weight.",
             "The 599-target subset excludes 401 original targets with documented direct use. "
             "Its cost metrics are exploratory. Allocated wall time is batch-dependent.", "",
             f"| Cohort | Generator | {base} | S | Difference [95% CI] | Tokens/target saved | "
             "Tokens/success saved | Seconds/success saved |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for pop, *_ in POPULATIONS:
        for row in tables["by_model"] + tables["macro"]:
            if row["cohort"] == pop:
                delta = f"{pretty(row['delta'])} [{pretty(row['low'])}, {pretty(row['high'])}]"
                fields = [pop, row["model"], pretty(row[base]), pretty(row["S"]), delta,
                          *(pretty(row[k]) for k in METRICS[1:])]
                lines.append("| " + " | ".join(fields) + " |")
    return "\n".join(lines) + "\n"


def write_outputs(out, tables, sources, data, base):
    out.mkdir(parents=True, exist_ok=False)
    checks = {}
    def save(name, value):
        with (out / name).open("xb") as f:
            f.write(value.encode("utf-8"))
        checks[name] = sha((out / name).read_bytes())
    def write_csv(name, columns, rows):
        with (out / name).open("x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        checks[name] = sha((out / name).read_bytes())
    write_csv(f"interactive_{base}.csv", FIELDS, (data[base][key] for key in sorted(data[base])))
    for name, rows in tables.items():
        write_csv(name + ".csv", list(rows[0]), rows)
    save("table.md", report(tables, base))
    meta = dict(comparison=f"S vs {base}", sources=sources,
                python=sys.version.split()[0], numpy=np.__version__, draws=DRAWS, seed=41027,
                scripts={f: sha((HERE / f).read_bytes()) for f in ("records47.py", "compare_as.py")},
                models=MODELS, rounds=[1, 2], rows_per_arm=len(data[base]),
                macro=tables["macro"], intervals="Paired paper/directory bootstrap, 95% pointwise")
    save("summary.json", json.dumps(meta, indent=2, allow_nan=False) + "\n")
    save("SHA256SUMS.txt", "".join(f"{v}  {k}\n" for k, v in sorted(checks.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--a", type=Path, help="Audited single-arm CSV (9,000 rows)")
    source.add_argument("--ledger", nargs="+", type=Path, help="Strict A ledger JSONL file(s)")
    parser.add_argument("--require-published", action="store_true",
                        help="Require each finalizer publication and check its manifest")
    parser.add_argument("--reference", type=Path, default=HERE / "interactive.csv")
    parser.add_argument("--out", required=True, type=Path, help="A new output directory")
    args = parser.parse_args()
    if args.require_published and not args.ledger:
        parser.error("--require-published requires --ledger")
    roster, data, sources = load_inputs(args)
    tables = analyze(data, roster, "A")
    write_outputs(args.out, tables, sources, data, "A")
    print(report(tables, "A"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as e:
        sys.exit(f"Comparison failed: {e}")
