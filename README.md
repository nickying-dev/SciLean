# SciLean

**Structure-Aware Proof Search in Lean and Applications to Numerous Open Problems in Graph Theory and Combinatorics**

[Read the paper](SciLean.pdf) · [LaTeX source](paper/SciLean.tex) · [Browse the 88 manuscripts](manuscripts/README.md) · [Download the complete volume](manuscripts/Supplementary-Manuscripts.pdf) · [Reproduce the statistics](experiments/README.md)

A useful lemma may supply a fact missing from an otherwise relevant list. SciLean scores candidate lemmas and takes account of the functions and relations in the goal that the selected lemmas have yet to cover. The paper studies the effects of this choice on proof search in Lean and describes how a similar question guides work on open problems.

## Proof search experiments

The [summary table](results/summary.csv) reports means across three generators. The recorded outcomes include all attempts, including failures. Section 3 describes the checks and budgets used in each comparison.

| Benchmark | Statements | Single draft A | Preliminary tactics and draft B | Reconstructed retrieval H | SciLean S |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 1,000 | 6.80% | 22.17% | 23.90% | 24.92% |
| Transfer | 500 | 35.20% | 59.20% | 60.87% | 60.93% |

H reconstructs selected retrieval steps of HyperLean using the same search limits as S. Across the six comparisons, S used 7.1–14.0% fewer tokens per verified proof than H. The paired intervals for the solve-rate differences include zero. The comparison with A measures the gain from the full procedure at higher token cost.

To reproduce the statistical analysis, use Python 3.12 with NumPy 2.3.5. From the root directory run

~~~sh
cd experiments
python -B reproduce.py
~~~

The [replication guide](experiments/README.md) explains the recorded trials, paired bootstrap and sensitivity checks. This analysis uses saved outcomes. Fresh generation and verification require model weights and Lean projects outside this archive.

## Lemma selection and proof search

[Selection code](experiments/records/reference/selector.py) · [Fitted parameters](search/weights) · [Lean tactics](search/lean/SciLean.lean)

The two graph networks and two multilayer perceptrons each have 6,625 parameters. The [evaluation script](search/evaluate.py) checks the saved parameters and compares ranking by relevance alone with selection by relevance and coverage on the same 212 validation targets. Each JSON file contains the selected epoch, the parameter arrays and their digest. Run the following command from the repository root with NumPy and CPU PyTorch installed. The numerical checks were tested with PyTorch 2.8.0.

~~~sh
python -B search/evaluate.py
~~~

The [Lean example](search/lean/Example.lean) illustrates the list search in isolation. It supplies the lemma names directly. The tactic tries the experimental templates on copies of the goal and replays the first successful tactic. From the repository root, with Lean 4.36.0, run

~~~sh
cd search/lean
lean -o SciLean.olean SciLean.lean
LEAN_PATH=. lean Example.lean
~~~

The example uses Lean alone. In a Mathlib project the unfolding template can also use ring and linear arithmetic tactics. The example tests a single component. The full experiments also used project-specific Lean environments and three external language models.

## Graph theory and combinatorics

The [subject index](manuscripts/README.md) lists M001–M088 with links to the individual papers, LaTeX sources and accompanying checks. The [offline index](manuscripts/Index.html) and the [volume](manuscripts/Supplementary-Manuscripts.pdf) also give the page ranges. Each manuscript contains its own argument, references and disclosure of AI assistance.

Section 4 uses an eight-vertex example to illustrate the question about clique covers studied in [M016](manuscripts/IndependentEdges/IndependentEdges.pdf). Appendix G also discusses [the inverse problem of Tait](manuscripts/Tait/Tait.pdf), [one-factorizations of cubic graphs](manuscripts/KotzigGraphs/KotzigGraphs.pdf), [threshold covers and partitions](manuscripts/ThresholdOrders/ThresholdOrders.pdf), [forest cuts](manuscripts/ForestCuts/ForestCuts.pdf) and [clique partitions above Mantel’s bound](manuscripts/CliquePartitions1017/CliquePartitions1017.pdf). These papers are separate mathematical contributions. The automated proof experiments use two different collections of Lean statements.

## Paper and figures

The [source directory](paper) includes the bibliography, conference style and the six figures used in the paper. Use a current TeX distribution with the standard packages, including eso-pic and forloop. From the paper directory, run pdfLaTeX on SciLean.tex, BibTeX on SciLean, then pdfLaTeX three more times to resolve all cross-references. The [volume builder](manuscripts/build_volume.py) reconstructs the accompanying volume from its individual papers.

## Integrity

[SHA256SUMS.txt](SHA256SUMS.txt) records the digest of each tracked file apart from the manifest itself. File contents are preserved byte for byte across platforms.
