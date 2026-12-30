"""Feature extraction, incidence model and list evaluation for the validation study."""
import gzip
import hashlib
import json
import math
import struct
from collections import Counter
from copy import deepcopy
from pathlib import Path

import torch
from torch import nn

DATA = Path(__file__).with_name("graphs.jsonl.gz")
DATA_SHA256 = "17a8d2e2970ed557ffe6d34f137982cf2bc22ca2d8b5bafc71bd5fa527527cd2"
SEEDS = (463725, 603259)
RULES = ("Jaccard similarity", "Network score", "Network score with coverage")


class Graph:
    """Candidate indices are local name ranks and resolve every selection tie."""

    def __init__(self, m, goal, rows):
        self.q = set(goal)
        self.degree = Counter(x for *_, symbols in rows for x in symbols)
        self.labels = []
        self.jaccard = []
        self.matches = []
        self.features = []
        self.left, self.right = [], []
        n = len(rows)
        for a, (j, inputs, length, iff, label, symbols) in enumerate(rows):
            # j is one-based in this target's entire prefix, before filtering.
            if not 1 <= j <= m:
                raise ValueError("Invalid prefix position")
            match = self.q.intersection(symbols)
            k, size = len(match), len(symbols)
            similarity = k / max(1, size + len(self.q) - k)
            self.features.append([
                1, 0, math.log1p(size) / 5, similarity,
                k / max(1, size), k / max(1, len(self.q)),
                math.log1p(m - j) / 6, math.log1p(inputs) / 4,
                math.log1p(length) / 7, iff,
            ])
            self.labels.append(label)
            self.jaccard.append(similarity)
            self.matches.append(match)
            self.left.extend([a] * size)
            self.right.extend(n + x for x in symbols)
        for x in sorted(self.q.union(self.degree)):
            d = self.degree[x]
            self.features.append([0, 1, math.log1p(d) / 6, int(x in self.q),
                                  d / n, 0, 0, 0, 0, 0])

    def greedy(self, scores):
        n = len(scores)
        w = {x: 1 + math.log((n + 1) / (self.degree[x] + 1)) for x in sorted(self.q)}
        total = sum(w.values()) or 1
        chosen, covered = [], set()

        def key(a):
            bonus = sum(w[x] for x in sorted(self.matches[a] - covered)) / total
            return (-(scores[a] + bonus), a)

        for _ in range(min(n, 4)):
            a = min((a for a in range(n) if a not in chosen), key=key)
            chosen.append(a)
            covered.update(self.matches[a])
        return chosen


def read_graphs():
    fit, valid = [], []
    digest = hashlib.sha256()
    groups = Counter()
    with gzip.open(DATA, "rb") as f:
        for line in f:
            digest.update(line)
            group, m, goal, rows = json.loads(line)
            groups[group] += 1
            if rows:
                split = valid if group < 11 else fit
                split.append(Graph(m, goal, rows))
    if digest.hexdigest() != DATA_SHA256:
        raise ValueError("Unexpected uncompressed graph digest")
    if set(groups) != set(range(107)):
        raise ValueError("Unexpected paper groups")
    for name, graphs, ids in (("Fit", fit, range(11, 107)), ("Validation", valid, range(11))):
        print(name, "targets", sum(groups[i] for i in ids), "nonempty", len(graphs),
              "pairs", sum(len(g.labels) for g in graphs),
              "positive pairs", sum(sum(g.labels) for g in graphs),
              "targets with positives", sum(any(g.labels) for g in graphs))
    return fit, valid


def batch(graphs):
    """Disjoint union with row-normalised adjacency and equal pool weights."""
    x, left, right, ids, labels, weights = [], [], [], [], [], []
    for g in graphs:
        offset, n = len(x), len(g.labels)
        x.extend(g.features)
        left.extend(offset + a for a in g.left)
        right.extend(offset + v for v in g.right)
        ids.extend(range(offset, offset + n))
        labels.extend(g.labels)
        weights.extend([1 / n] * n)
    edges = torch.tensor([left + right, right + left], dtype=torch.long)
    row, col = edges
    degree = col.bincount(minlength=len(x)).clamp_min(1).float()
    adj = torch.sparse_coo_tensor(edges, 1 / degree[row], (len(x), len(x))).coalesce()
    return (torch.tensor(x, dtype=torch.float32), adj, torch.tensor(ids),
            torch.tensor(labels, dtype=torch.float32), torch.tensor(weights))


def batches(graphs):
    return [batch(graphs[i:i + 48]) for i in range(0, len(graphs), 48)]


class Selector(nn.Module):
    def __init__(self):
        super().__init__()
        self.enc = nn.Linear(10, 32)
        self.layers = nn.ModuleList(nn.Linear(64, 32) for _ in range(3))
        self.out = nn.Linear(32, 1)

    def forward(self, x, adj, ids):
        h = self.enc(x).relu()
        for layer in self.layers:
            h = layer(torch.cat((h, torch.sparse.mm(adj, h)), 1)).relu()
        return self.out(h[ids]).flatten()


def top(scores):
    return sorted(range(len(scores)), key=lambda j: (-scores[j], j))[:4]


@torch.no_grad()
def evaluate(model, graphs, data):
    model.eval()
    scores = torch.cat([model(*b[:3]).sigmoid() for b in data]).tolist()
    hits, found = [0] * 3, [0] * 3
    start = 0
    for g in graphs:
        stop = start + len(g.labels)
        local = scores[start:stop]
        start = stop
        for i, order in enumerate((top(g.jaccard), top(local), g.greedy(local))):
            k = sum(g.labels[a] for a in order)
            hits[i] += int(k > 0)
            found[i] += k
    return list(zip(hits, found))


