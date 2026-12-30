# Graph theory and combinatorics

[SciLean](../README.md) · [Complete volume](Supplementary-Manuscripts.pdf) · [Table of contents](Contents.csv) · [Offline index](Index.html)

The volume contains 88 mathematical manuscripts. Each directory contains the individual PDF, its self-contained LaTeX source and any accompanying checks. The manuscript identifiers and volume pages below match Appendix G of SciLean. Page numbers in the individual PDFs start at one.

To compile an individual paper, run pdfLaTeX twice on its source with shell escape disabled. The [volume builder](build_volume.py) combines the PDFs and links the contents to their first pages. It uses Python 3.12, pypdf 6.21 and ReportLab 4.4.

## Puzzles, games and tours

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M001 | [The Minimum Number of Moves in the Inverse Problem of Tait](Tait/Tait.pdf) | 5–8 | [TeX](Tait/Tait.tex) | [1](Tait/verify_tait.py) |
| M002 | [Dudeney's Grasshopper Puzzle and the Diameter of the Puzzle Graph](Grasshopper/Grasshopper.pdf) | 9–13 | [TeX](Grasshopper/Grasshopper.tex) | [1](Grasshopper/verify_grasshopper.py) |
| M003 | [The Maximum Score in Dudeney's Domino Solitaire](Domino/Domino.pdf) | 14–16 | [TeX](Domino/Domino.tex) | [1](Domino/verify_domino.cpp) · [2](Domino/check_plays.py) |
| M004 | [Dudeney's Bishop Problem on Rectangular Boards](Bishop/Bishop.pdf) | 17–20 | [TeX](Bishop/Bishop.tex) | [1](Bishop/verify_bishop.py) |
| M005 | [Prescribed Positions in a Counter-Stacking Problem](Counters/Counters.pdf) | 21–24 | [TeX](Counters/Counters.tex) | [1](Counters/CheckCounters.py) |
| M022 | [Angles and Straight Lines in Knight's Tours](Angles/Angles.pdf) | 103–105 | [TeX](Angles/Angles.tex) | [1](Angles/angles.cpp) · [2](Angles/three_lines.py) · [3](Angles/verify_angles.py) |
| M027 | [The Knight Game on a Torus](KnightGame/KnightGame.pdf) | 125–128 | [TeX](KnightGame/KnightGame.tex) | [1](KnightGame/CheckKnight.py) |
| M028 | [Wazir Tours with the Square Numbers in One Row](Wazir/Wazir.pdf) | 129–132 | [TeX](Wazir/Wazir.tex) | [1](Wazir/verify_wazir.py) |
| M038 | [Digit Arrays Whose Rows and Columns Are Squares](Squares/Squares.pdf) | 182–184 | [TeX](Squares/Squares.tex) | [1](Squares/enumerate_squares.cpp) · [2](Squares/check_square_arrays.py) · [3](Squares/verify_squares.cpp) |

## Enumeration and designs

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M006 | [Counting Graphs with Prescribed Actions on the Vertices and Edges](VertexAndLineGroups/VertexAndLineGroups.pdf) | 25–29 | [TeX](VertexAndLineGroups/VertexAndLineGroups.tex) | [1](VertexAndLineGroups/verify_vertex_line_groups.py) |
| M007 | [Counting Graphs by Their Chromatic Number](ColorableGraphs/ColorableGraphs.pdf) | 30–33 | [TeX](ColorableGraphs/ColorableGraphs.tex) | [1](ColorableGraphs/verify_colorable.py) |
| M008 | [Enumerating Graphs by Distances, Cycle Lengths and Connectivity](GraphEnumeration/GraphEnumeration.pdf) | 34–39 | [TeX](GraphEnumeration/GraphEnumeration.tex) | [1](GraphEnumeration/verify_graph_enumeration.py) |
| M009 | [Indecomposable Two-Terminal Series-Parallel Networks](IndecomposableNetworks/IndecomposableNetworks.pdf) | 40–45 | [TeX](IndecomposableNetworks/IndecomposableNetworks.tex) | [1](IndecomposableNetworks/verify_networks.py) |
| M010 | [Counting Line Graphs and Total Graphs by Order and Size](LineAndTotalGraphs/LineAndTotalGraphs.pdf) | 46–49 | [TeX](LineAndTotalGraphs/LineAndTotalGraphs.tex) | [1](LineAndTotalGraphs/verify_line_total_graphs.py) |
| M011 | [The Distribution of the Slater Index of a Tournament](SlaterDistribution/SlaterDistribution.pdf) | 50–55 | [TeX](SlaterDistribution/SlaterDistribution.tex) | [1](SlaterDistribution/verify_slater_distribution.py) |
| M023 | [A Characterization of Orthogonal Contrasts by Their Products](Contrasts/Contrasts.pdf) | 106–108 | [TeX](Contrasts/Contrasts.tex) | [1](Contrasts/verify_contrasts.py) |
| M024 | [Two Problems of Kageyama on Variance-Balanced Block Designs](Kageyama/Kageyama.pdf) | 109–111 | [TeX](Kageyama/Kageyama.tex) | — |
| M032 | [Ordered Partitions and Real Zeros under Graph Substitution](OrderedPartitions/OrderedPartitions.pdf) | 156–159 | [TeX](OrderedPartitions/OrderedPartitions.tex) | [1](OrderedPartitions/verify_ordered_partitions.py) |
| M037 | [Automorphism Groups of Nested Balanced Incomplete Block Designs](Nested/Nested.pdf) | 179–181 | [TeX](Nested/Nested.tex) | — |
| M053 | [Interchanging the Two Periods in the Treatment Number](TreatmentPeriods/TreatmentPeriods.pdf) | 218–219 | [TeX](TreatmentPeriods/TreatmentPeriods.tex) | [1](TreatmentPeriods/closed_states.txt) · [2](TreatmentPeriods/check.py) |

## Graph structure and bounds

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M012 | [One-Factorizations and Edge Reductions of Strongly Hamiltonian Cubic Graphs](KotzigGraphs/KotzigGraphs.pdf) | 56–64 | [TeX](KotzigGraphs/KotzigGraphs.tex) | [1](KotzigGraphs/CheckReductions.py) · [2](KotzigGraphs/verify_kotzig.py) · [3](KotzigGraphs/verify_tait.py) |
| M015 | [Two Extremal Problems of Vizing on Coverings and Spanning Forests](EconomicalCoverings/EconomicalCoverings.pdf) | 78–81 | [TeX](EconomicalCoverings/EconomicalCoverings.tex) | [1](EconomicalCoverings/verify_economical.cpp) · [2](EconomicalCoverings/verify_frames.cpp) |
| M016 | [Independent Edges and the Edge Clique Cover Number](IndependentEdges/IndependentEdges.pdf) | 82–85 | [TeX](IndependentEdges/IndependentEdges.tex) | [1](IndependentEdges/verify_independent_edges.cpp) |
| M017 | [Induced Stars in Regular Graphs with Bounded Smallest Eigenvalue](InducedStars/InducedStars.pdf) | 86–89 | [TeX](InducedStars/InducedStars.tex) | [1](InducedStars/verify_stars.py) |
| M018 | [On a Question of Rosa on Edge Deletion in Planar Laman Graphs](RosaDeletion/RosaDeletion.pdf) | 90–93 | [TeX](RosaDeletion/RosaDeletion.tex) | [1](RosaDeletion/verify_rosa.py) |
| M019 | [Two Coloring Problems on Normal Maps](SimultaneousMapColorings/SimultaneousMapColorings.pdf) | 94–95 | [TeX](SimultaneousMapColorings/SimultaneousMapColorings.tex) | [1](SimultaneousMapColorings/verify_simultaneous_maps.py) |
| M020 | [Connectivity and Girth in Infinite Graphs](InfiniteConnectivity/InfiniteConnectivity.pdf) | 96–98 | [TeX](InfiniteConnectivity/InfiniteConnectivity.tex) | — |
| M026 | [Forbidden Subgraphs and the Bandwidth of a Graph](Bandwidth/Bandwidth.pdf) | 118–124 | [TeX](Bandwidth/Bandwidth.tex) | [1](Bandwidth/verify_bandwidth.py) |
| M031 | [Clique Dimension and the Double Competition Number](CliqueDimension/CliqueDimension.pdf) | 144–155 | [TeX](CliqueDimension/CliqueDimension.tex) | — |
| M035 | [Complementary Graphs with the Same Number of Spanning Trees](ComplementaryTrees/ComplementaryTrees.pdf) | 168–172 | [TeX](ComplementaryTrees/ComplementaryTrees.tex) | [1](ComplementaryTrees/verify_complementary_trees.py) |
| M041 | [Bounding the Cost of Independence for Odd Cycle Transversals](OddTransversals/OddTransversals.pdf) | 190–193 | [TeX](OddTransversals/OddTransversals.tex) | — |
| M045 | [Restricted Star Coloring is NP-Complete on Chordal Graphs](ChordalStars/ChordalStars.pdf) | 200–201 | [TeX](ChordalStars/ChordalStars.tex) | — |
| M048 | [Connectivity and Strong Rainbow Numbers in Planar and Outerplanar Graphs](StrongRainbow/StrongRainbow.pdf) | 207–208 | [TeX](StrongRainbow/StrongRainbow.tex) | — |
| M050 | [A Sharp Independence Bound for Orientable Burning](OrientableBurning/OrientableBurning.pdf) | 213 | [TeX](OrientableBurning/OrientableBurning.tex) | — |
| M052 | [Upper Clique Transversal on Graphs of Linear Mim-Width at Most Two](CliqueTransversal/CliqueTransversal.pdf) | 216–217 | [TeX](CliqueTransversal/CliqueTransversal.tex) | — |
| M054 | [Disjoint Clubs in Bipartite Graphs](BipartiteClubs/BipartiteClubs.pdf) | 220–224 | [TeX](BipartiteClubs/BipartiteClubs.tex) | — |
| M059 | [Equal Triameters of Complementary Graphs](Triameter/Triameter.pdf) | 234 | [TeX](Triameter/Triameter.tex) | — |
| M062 | [Recognizing Full Clique Expansions of Bipartite Graphs](CliqueExpansions/CliqueExpansions.pdf) | 238 | [TeX](CliqueExpansions/CliqueExpansions.tex) | — |
| M072 | [Optimal Metric Tournaments Can Require Cycles of Length Five](MetricTournament/MetricTournament.pdf) | 261–262 | [TeX](MetricTournament/MetricTournament.tex) | — |
| M088 | [Clique Partitions Just Above Mantel's Bound](CliquePartitions1017/CliquePartitions1017.pdf) | 305–316 | [TeX](CliquePartitions1017/CliquePartitions1017.tex) | — |

## Geometry, orders and representations

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M013 | [Unit-Distance Representations of Graphs of Large Girth](UnitDistances/UnitDistances.pdf) | 65–73 | [TeX](UnitDistances/UnitDistances.tex) | — |
| M025 | [Nonforcing Pairs and Unipathic Digraphs of Partially Ordered Sets](NonforcingPairs/NonforcingPairs.pdf) | 112–117 | [TeX](NonforcingPairs/NonforcingPairs.tex) | [1](NonforcingPairs/verify_nonforcing_pairs.py) · [2](NonforcingPairs/verify_unipathic.py) |
| M030 | [Ferrers Completions, Threshold Covers and Partitions](ThresholdOrders/ThresholdOrders.pdf) | 136–143 | [TeX](ThresholdOrders/ThresholdOrders.tex) | — |
| M033 | [Induced Subgraphs of Common Factor Graphs](CommonDivisorGraphs/CommonDivisorGraphs.pdf) | 160–164 | [TeX](CommonDivisorGraphs/CommonDivisorGraphs.tex) | [1](CommonDivisorGraphs/verify_common_factor.py) |
| M034 | [The Dimension of Posets of Given Height and Interval Dimension](BiTolerance/BiTolerance.pdf) | 165–167 | [TeX](BiTolerance/BiTolerance.tex) | [1](BiTolerance/verify_bi_tolerance.py) |
| M036 | [Containment Orders of Plane Ellipses](EllipseOrders/EllipseOrders.pdf) | 173–178 | [TeX](EllipseOrders/EllipseOrders.tex) | — |

## Colouring and labelling

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M014 | [Prime-Magic Labelings of Graphs](PrimeMagic/PrimeMagic.pdf) | 74–77 | [TeX](PrimeMagic/PrimeMagic.tex) | — |
| M021 | [Uniform Colorings of the Square Lattice](Windows/Windows.pdf) | 99–102 | [TeX](Windows/Windows.tex) | [1](Windows/verify_windows.py) |
| M029 | [A Felicitous Labeling of the Disjoint Union of a Cycle and a Path](Shee/Shee.pdf) | 133–135 | [TeX](Shee/Shee.tex) | [1](Shee/CheckShee.py) |
| M039 | [Resolving Edge Colorings of Complete Graphs, Complete Bipartite Graphs and Sunlets](ResolvingEdges/ResolvingEdges.pdf) | 185–187 | [TeX](ResolvingEdges/ResolvingEdges.tex) | — |
| M040 | [Packing Coloring Remains NP-Complete on Trees of Pathwidth Five or Less](PackingPathwidth/PackingPathwidth.pdf) | 188–189 | [TeX](PackingPathwidth/PackingPathwidth.tex) | — |
| M046 | [An Arithmetic Obstruction to Leech Labelings of Complete Graphs](LeechComplete/LeechComplete.pdf) | 202 | [TeX](LeechComplete/LeechComplete.tex) | — |
| M047 | [Conflict-Free Open-Neighborhood Colorings on Intervals and Subtrees](ConflictFreeOpen/ConflictFreeOpen.pdf) | 203–206 | [TeX](ConflictFreeOpen/ConflictFreeOpen.tex) | — |
| M056 | [Maximizing the Number of Fixed Edges in a Proper Edge Labeling](MaxOneEdges/MaxOneEdges.pdf) | 228–229 | [TeX](MaxOneEdges/MaxOneEdges.tex) | — |
| M060 | [Precoloring Extension with Exact Demands on Graphs of Maximum Degree Two](PrecoloringDemands/PrecoloringDemands.pdf) | 235–236 | [TeX](PrecoloringDemands/PrecoloringDemands.tex) | — |
| M061 | [Bijective Product Cordial Labelings of All Bistars](BistarProducts/BistarProducts.pdf) | 237 | [TeX](BistarProducts/BistarProducts.tex) | — |
| M073 | [Tight b-Colorings with Bounded Independence Number](TightColourings/TightColourings.pdf) | 263–264 | [TeX](TightColourings/TightColourings.tex) | — |
| M075 | [Coincidence and Separation of List Coloring Parameters in Hypergraphs](HypergraphLists/HypergraphLists.pdf) | 267–270 | [TeX](HypergraphLists/HypergraphLists.tex) | — |
| M079 | [Equality in Two Lower Bounds for Frugal Coloring](FrugalEquality/FrugalEquality.pdf) | 280–282 | [TeX](FrugalEquality/FrugalEquality.tex) | — |
| M087 | [Computing the Integral List Packing Number at Bounded Treewidth](ListPacking/ListPacking.pdf) | 303–304 | [TeX](ListPacking/ListPacking.tex) | — |

## Domination and distance

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M042 | [Total Roman Domination in Rooted Products](RootRoman/RootRoman.pdf) | 194–195 | [TeX](RootRoman/RootRoman.tex) | — |
| M043 | [Sharp Complementary Bounds for the Quasi-Total Strong Differential](Differential/Differential.pdf) | 196 | [TeX](Differential/Differential.tex) | — |
| M044 | [Balanced Domination in Trees and Bipartite Graphs](TreeBalanced/TreeBalanced.pdf) | 197–199 | [TeX](TreeBalanced/TreeBalanced.tex) | — |
| M057 | [Waiter–Client Domination Games on Split Graphs](WaiterDomination/WaiterDomination.pdf) | 230 | [TeX](WaiterDomination/WaiterDomination.tex) | — |
| M058 | [Roman Three-Domination on Interval Graphs and under Structural Parameters](RomanThree/RomanThree.pdf) | 231–233 | [TeX](RomanThree/RomanThree.tex) | — |
| M070 | [Twofold Domination at Distance Two in Butterfly Networks](ButterflyTwoHop/ButterflyTwoHop.pdf) | 257–258 | [TeX](ButterflyTwoHop/ButterflyTwoHop.tex) | — |
| M071 | [Two-Fair Domination in Rectangular Supergrids](FairSupergrids/FairSupergrids.pdf) | 259–260 | [TeX](FairSupergrids/FairSupergrids.tex) | — |
| M074 | [Perfect Italian Domination by Two-Sided Interval Summaries](ItalianIntervals/ItalianIntervals.pdf) | 265–266 | [TeX](ItalianIntervals/ItalianIntervals.tex) | — |
| M080 | [Algorithms and Parameterized Complexity for Global Roman Domination](GlobalRoman/GlobalRoman.pdf) | 283–285 | [TeX](GlobalRoman/GlobalRoman.tex) | — |
| M081 | [Minimum Dominating Sets in Caterpillars and Edited Binary Trees](DominionTrees/DominionTrees.pdf) | 286–290 | [TeX](DominionTrees/DominionTrees.tex) | — |
| M082 | [Proper Total Domination in Joins with an Independent Set](ProperTotalJoins/ProperTotalJoins.pdf) | 291–292 | [TeX](ProperTotalJoins/ProperTotalJoins.tex) | — |

## Algorithms and reconfiguration

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M049 | [Graph Similarity under Spectral and Distance Constraints](GraphSimilarity/GraphSimilarity.pdf) | 209–212 | [TeX](GraphSimilarity/GraphSimilarity.tex) | — |
| M051 | [Minimum Relaxed Agreement Forests on Two Caterpillars](CaterpillarAgreement/CaterpillarAgreement.pdf) | 214–215 | [TeX](CaterpillarAgreement/CaterpillarAgreement.tex) | — |
| M064 | [The Complexity of Irregularizing Walks](IrregularWalks/IrregularWalks.pdf) | 241–243 | [TeX](IrregularWalks/IrregularWalks.tex) | — |
| M065 | [Sliding and Jumping Connected Components of Prescribed Orders](ComponentMoves/ComponentMoves.pdf) | 244–246 | [TeX](ComponentMoves/ComponentMoves.tex) | — |
| M066 | [Minimizing Total Vertex Pushes on Trees and Sparse Graphs](TotalPushes/TotalPushes.pdf) | 247–249 | [TeX](TotalPushes/TotalPushes.tex) | — |
| M067 | [Maximum Edge Bicliques in Circular Convex Bipartite Graphs](CircularBicliques/CircularBicliques.pdf) | 250–251 | [TeX](CircularBicliques/CircularBicliques.tex) | — |
| M068 | [Recognizing Domination Reconfiguration Graphs with Addition, Removal and Sliding](DominatingSets/DominatingSets.pdf) | 252–253 | [TeX](DominatingSets/DominatingSets.tex) | — |
| M077 | [Reconfiguring Independent Sets on Graphs with Few Induced Four-Vertex Paths](FewPathsReconfiguration/FewPathsReconfiguration.pdf) | 273–275 | [TeX](FewPathsReconfiguration/FewPathsReconfiguration.tex) | — |
| M078 | [Token Sliding on Grids, Cylinders and Tori](SlidingProducts/SlidingProducts.pdf) | 276–279 | [TeX](SlidingProducts/SlidingProducts.tex) | — |
| M083 | [Sharpness of Station Bounds and a Polynomial-Time Approximation Scheme for Discrete Emergency Vertex Cover](StationBounds/StationBounds.pdf) | 293–295 | [TeX](StationBounds/StationBounds.tex) | — |
| M084 | [Edge Exchanges in Shortest-Path and Search-Tree Graphs](TreeExchanges/TreeExchanges.pdf) | 296–298 | [TeX](TreeExchanges/TreeExchanges.tex) | — |
| M085 | [Computing Weak Closure in Linear Time at Fixed Degeneracy](WeakClosure/WeakClosure.pdf) | 299–300 | [TeX](WeakClosure/WeakClosure.tex) | — |
| M086 | [Reconfiguring Bicliques with Variable Part Sizes](BicliqueMoves/BicliqueMoves.pdf) | 301–302 | [TeX](BicliqueMoves/BicliqueMoves.tex) | — |

## Random graphs and conflicts

| ID | Manuscript | Pages | Source | Checks |
|:---|:---|---:|:---|:---|
| M055 | [Triangles and Connectivity in Locally Dependent Random Graphs](LocalDependence/LocalDependence.pdf) | 225–227 | [TeX](LocalDependence/LocalDependence.tex) | — |
| M063 | [Monochromatic Components at Diverging Average Degree](MonochromaticTransfer/MonochromaticTransfer.pdf) | 239–240 | [TeX](MonochromaticTransfer/MonochromaticTransfer.tex) | — |
| M069 | [Forest Cuts in the Random Graph Process](ForestCuts/ForestCuts.pdf) | 254–256 | [TeX](ForestCuts/ForestCuts.tex) | — |
| M076 | [The Sharp Palette Threshold for Random Single Conflicts](RandomConflicts/RandomConflicts.pdf) | 271–272 | [TeX](RandomConflicts/RandomConflicts.tex) | — |

## Reproducing the finite computations

Use Python 3.11 or later with assertions enabled. The checks in InducedStars use NumPy. The remaining Python files use the standard library. Compile each C++ program separately with GNU g++ in C++17 mode, with optimization and assertions enabled. Work in the directory of the manuscript. For example, the angle enumeration can be run as follows on a system with GNU g++ and Python 3.

    g++ -O3 -std=c++17 angles.cpp -o angles
    ./angles
    python3 three_lines.py
    python3 verify_angles.py



The following checks accompany finite arguments.

* Angles uses the four commands above. Keep Angles.tex in the same directory.
* Domino uses verify_domino.cpp for the optimum and check_plays.py to replay the displayed plays.
* Squares uses check_square_arrays.py for individual arrays. Run the executable built from enumerate_squares.cpp with argument 8, or verify_squares.cpp with argument 7 for a second check through order 7.
* TreatmentPeriods uses check.py to check the transitions in closed_states.txt. Both files must be in the same directory.

SimultaneousMapColorings invokes the Four Color Theorem. The other companion programs test examples and identities in the proofs. The [file index](Contents.csv) gives the corresponding page ranges and verification files.

M087 (ListPacking) gives a direct dynamic programming proof of an existing theorem of Kashima, Maezawa and Zhu.
