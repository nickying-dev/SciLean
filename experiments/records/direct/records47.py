"""Validate all roster keys, rounds, arms, outcomes and costs before comparison."""
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = ("deepseek", "goedel", "qwen35")
FIELDS = "model cohort block id run arm success tokens_in tokens_out wall prior drafts".split()
ROSTER_SHA = "84e02afe6a20d2427d7c070acdedcaf50d2f27e7c25b6fc0015cde8d3f801be3"
REFERENCE_SHA = "229239902c08bcc3bb93ce6c16556790d81036d91415487605930969af3f7f30"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_file(path, log, pin=None):
    data = path.read_bytes()
    digest = sha(data)
    if pin:
        require(digest == pin, f"{path} has changed, expected SHA-256 {pin}")
    log.append(dict(file=path.name, size=len(data), sha256=digest))
    return data


def csv_rows(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    require(sorted(reader.fieldnames or []) == sorted(FIELDS), f"Expected columns {FIELDS}")
    for r in reader:
        require(None not in r and None not in r.values(), f"Bad CSV line {reader.line_num}")
        yield r


def load_roster(log):
    raw = read_file(HERE / "roster.csv", log, ROSTER_SHA)
    return {(r["cohort"], r["id"]): r for r in csv.DictReader(io.StringIO(raw.decode()))}


def ledger_row(r, roster, arm):
    """Check the strict verdict in the audit ledger. Never use provisional as success."""
    co, tid, run = r["cohort"], r["id"], r["round"]
    label = (r["model"], co, tid, run, arm)
    require(type(run) is int and run in (1, 2) and r["arm"] == arm, f"Wrong arm/round {label}")
    if arm == "A":
        require(r["pre"] is False and r["queries"] == 0 and r["attempts"] == ["draft"]
                and r["debug"] == r["checks1"] == 1, f"Unexpected A policy trace {label}")
    key = roster[co, tid]
    require((r["block"], r["digest"]) == (key["name"], key["digest"]),
            f"Raw block or statement digest mismatch {label}")
    require(type(r["solved"]) is bool and type(r["provisional"]) is bool,
            f"Expected audited booleans {label}")
    review, proof = r["review"], r["proof_sha256"]
    if r["provisional"]:
        require(isinstance(proof, str) and re.fullmatch("[0-9a-f]{64}", proof)
                and isinstance(review, dict) and review["proof_sha256"] == proof,
                f"Missing or inconsistent proof review {label}")
        require(type(review["flags"]) is list and type(review["replay_ok"]) is bool
                and type(review["axioms_agree"]) is bool, f"Invalid review fields {label}")
        strict = review["replay_ok"] and review["axioms_agree"] and not review["flags"]
        require(r["solved"] is strict and review["strict"] is strict, f"Audit conflict {label}")
    else:
        require(not r["solved"] and review is None and proof is None,
                f"Unexpected unaudited success or proof {label}")
    for k in ("tokens_in", "tokens_out", "drafts"):
        require(type(r[k]) is int, f"Expected integer {k} {label}")
    require(type(r["wall"]) in (float, int), f"Expected numeric wall {label}")
    return dict(model=r["model"], cohort=co, block=key["block"], id=tid, run=str(run),
                arm=arm, success=str(int(r["solved"])), tokens_in=str(r["tokens_in"]),
                tokens_out=str(r["tokens_out"]), wall=str(r["wall"]), prior=key["prior"],
                drafts=str(r["drafts"]))


def unique_fields(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs), "Duplicate field in JSON")
    return value


def verify_publication(path, raw, log):
    """Authenticate the finalizer's publication state and the two tables used here."""
    parent = path.parent
    require(path.name == "ledger.jsonl", f"Expected ledger.jsonl in {parent}")
    status = json.loads(read_file(parent / "status.json", log), object_pairs_hook=unique_fields)
    require(status["state"] == "complete" and status["published"] is True and status["arm"] == "A"
            and status["model"] in MODELS and status["rows"] == 3000 and status["missing"] == []
            and status["counts"] == {"original": 2000, "transfer": 1000},
            f"Incomplete publication {path}")
    roster_sha = "32e4a96b1fb29bfe405ed599e3b3a53cef602812b2c5f843d880d2828ef0ef8d"
    require(status["ledger_sha256"] == sha(raw) and status["roster_sha256"] == roster_sha,
            f"Changed publication {path}")
    manifest = read_file(parent / "SHA256SUMS.txt", log, status["sha256sums"])
    entries = unique_fields([(name, h) for h, name in
                             (s.split("  ", 1) for s in manifest.decode().splitlines())])
    read_file(parent / "roster.jsonl", log, roster_sha)
    require(entries["ledger.jsonl"] == sha(raw) and entries["roster.jsonl"] == roster_sha,
            f"Bad publication manifest {path}")
    return status["model"]


def read_ledgers(paths, roster, log, published):
    for path in paths:
        data = read_file(path, log)
        meta = log[-1]
        model = verify_publication(path, data, log) if published else None
        if model:
            meta["published_model"] = model
        for line_no, line in enumerate(data.splitlines(), 1):
            try:
                r = json.loads(line, object_pairs_hook=unique_fields)
                require(not model or model == r["model"], "Incorrect model for publication")
                yield ledger_row(r, roster, "A")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{path} line {line_no}: {exc}") from exc


def index(rows, roster, arms):
    """Express the full Cartesian design once. Equal row counts alone are insufficient."""
    data = {arm: {} for arm in arms}
    expected = {(co, model, tid, run) for co, tid in roster for model in MODELS for run in "12"}
    for r in rows:
        co, model, tid, run, arm = (r[k] for k in ("cohort", "model", "id", "run", "arm"))
        k = co, model, tid, run
        require(k in expected and arm in data, f"Unexpected key {k}, arm {arm}")
        require(k not in data[arm], f"Duplicate {k}, arm {arm}")
        info = roster[co, tid]
        require((r["block"], r["prior"]) == (info["block"], info["prior"]),
                f"Block or prior mismatch {k}, arm {arm}")
        require(r["success"] in ("0", "1"), f"Invalid success {k}")
        require(all(re.fullmatch(r"[0-9]+", r[f]) for f in ("tokens_in", "tokens_out", "drafts")),
                f"Invalid token or draft count {k}")
        wall = float(r["wall"])
        require(math.isfinite(wall) and wall >= 0, f"Invalid wall time {k}")
        if arm == "A":
            require(int(r["drafts"]) == 1 and 1 <= int(r["tokens_in"]) <= 3584
                    and 1 <= int(r["tokens_out"]) <= 512, f"Invalid single-draft A budget {k}")
        data[arm][k] = r
    for arm in arms:
        missing = expected - data[arm].keys()
        require(not missing, f"Missing {len(missing)} rows for {arm}, e.g. {sorted(missing)[:2]}")
    return data


def load_inputs(args):
    sources = []
    roster = load_roster(sources)
    ref = read_file(args.reference, sources, REFERENCE_SHA)
    data = index(csv_rows(ref), roster, "BHS")
    rows = (csv_rows(read_file(args.a, sources)) if args.a else
            read_ledgers(args.ledger, roster, sources, args.require_published))
    data.update(index(rows, roster, "A"))
    return roster, data, sources
