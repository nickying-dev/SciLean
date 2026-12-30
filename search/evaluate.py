"""Evaluate the archived graph and MLP selectors without refitting them."""

import hashlib
import json
from pathlib import Path
import sys

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiments" / "records" / "reference"))
from refit import MLP
from selector import Selector, SEEDS, read_graphs, batches, evaluate


def load(kind, seed):
    data = json.loads((HERE / "weights" / f"{kind}-{seed}.json").read_text("utf8"))
    if (data["architecture"], data["seed"]) != (kind, seed):
        raise ValueError("Incorrect architecture or seed")
    state = {name: torch.tensor(x, dtype=torch.float32)
             for name, x in data["state_dict"].items()}
    raw = b"".join(state[k].numpy().astype("<f4").tobytes() for k in sorted(state))
    if len(raw) != 4 * 6625 or hashlib.sha256(raw).hexdigest() != data["parameter_sha256"]:
        raise ValueError("The parameter digest does not match")
    model = {"gnn": Selector, "mlp": MLP}[kind]()
    model.load_state_dict(state, strict=True)
    return model.eval(), data["validation"]


def main():
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    _, validation = read_graphs()
    data = batches(validation)
    print("Hits and references recovered with and without coverage")
    for kind in ("gnn", "mlp"):
        for seed in SEEDS:
            model, expected = load(kind, seed)
            _, score, coverage = evaluate(model, validation, data)
            print(kind, seed, "score", score, "coverage", coverage)
            if list(score) != expected["score"] or list(coverage) != expected["coverage"]:
                raise ValueError(f"Validation counts differ for {kind}, seed {seed}")


if __name__ == "__main__":
    main()
