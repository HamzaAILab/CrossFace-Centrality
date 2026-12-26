# Cross-Face | Reproduction report

Source: Ibrahim, Missaoui and Vaillancourt, [IEEE Access 8 (2020), 206901–206913](https://doi.org/10.1109/ACCESS.2020.3038306), §§III–IV. Results below are new measurements. Published rankings are transcribed from Table 3.

The figure3.csv file contains the persistent infection results and figure3-sir.csv contains the one-step recovery results. The table and figure numbers refer to the article.

## Graph and ranking checks

| Graph | Nodes | Edges | Maximal cliques above size 2 | Face bridges | Published CF | Computed CF |
|---|---:|---:|---:|---:|---|---|
| Email | 1133 | 5451 | 2045 | 1071 | [105, 333, 23, 16, 76] | [105, 196, 16, 42, 204] |
| Netscience | 1589 | 2742 | 392 | 16 | [78, 281, 150, 516, 301] | [78, 46, 152, 670, 33] |
| USAir97 | 332 | 2126 | 634 | 10 | [118, 261, 255, 201, 152] | [118, 255, 261, 152, 182] |
| Jazz | 198 | 2742 | 738 | 3 | [60, 136, 132, 168, 108] | [136, 17, 60, 70, 158] |

### Exact top-five comparisons

| Method | Matching ordered lists | Mean common nodes out of five |
|---|---:|---:|
| CF | 0 / 4 | 2.25 |
| Degree | 4 / 4 | 5.00 |
| Betweenness | 4 / 4 | 5.00 |
| Closeness | 4 / 4 | 5.00 |
| Eigenvector | 4 / 4 | 5.00 |
| K-shell | 1 / 4 | 2.00 |
| Heatmap | 0 / 4 | 1.75 |

The top-five check uses ascending numeric IDs to break ties. The cutoff tie sets are recorded in table3.csv. A different tie order may affect k-shell comparisons. Changing the spreading simulation cannot change deterministic centralities.

## Experiment I · Mean Kendall τ-a across spreading probabilities

Each source node starts 1,000 trials at each of 10 probabilities for each model. Each trial lasts at most 10 steps. SI permits repeated attempts. SIR permits transmission for one step before recovery. Both measure cumulative reach. The mean below is a descriptive summary of the newly computed curves.

| Graph | Model | CF | Degree | Betweenness | Closeness | Eigenvector | K-shell | Heatmap |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Email | SI | 0.738 | 0.796 | 0.654 | 0.847 | 0.864 | 0.785 | 0.677 |
| Email | SIR | 0.739 | 0.808 | 0.653 | 0.801 | 0.847 | 0.790 | 0.680 |
| Netscience | SI | 0.484 | 0.729 | 0.191 | 0.770 | 0.812 | 0.688 | -0.162 |
| Netscience | SIR | 0.506 | 0.817 | 0.200 | 0.653 | 0.712 | 0.764 | -0.056 |
| USAir97 | SI | 0.627 | 0.771 | 0.536 | 0.807 | 0.896 | 0.786 | 0.527 |
| USAir97 | SIR | 0.621 | 0.761 | 0.530 | 0.786 | 0.885 | 0.777 | 0.518 |
| Jazz | SI | 0.644 | 0.786 | 0.522 | 0.738 | 0.685 | 0.615 | 0.651 |
| Jazz | SIR | 0.632 | 0.878 | 0.501 | 0.723 | 0.832 | 0.750 | 0.627 |

### Check against Figure 3

Equation (15) divides by all unordered pairs. A tie in either vector contributes zero. Even perfect ordering of all untied pairs cannot exceed the fraction of pairs untied in the centrality vector. This bound is independent of transmission dynamics.

| Dataset | Maximum possible CF τ-a | Measured peak SI | Measured peak SIR |
|---|---:|---:|---:|
| Email | 0.9669 | 0.7754 | 0.7918 |
| Netscience | 0.5733 | 0.5111 | 0.5119 |
| USAir97 | 0.8836 | 0.6540 | 0.6866 |
| Jazz | 0.9791 | 0.6941 | 0.6644 |

On Netscience the published Cross-Face curve reaches approximately 0.91 (Figure 3b). The reconstructed scores and the all-pairs denominator in Equation (15) cannot produce that value. A different ranking or tie convention could change the comparison. The tau_b column is diagnostic only.

## Experiment II · Runtime

The figure4.csv files contain total seconds, standard deviation across runs, mean seconds per node and scoring time. The same deterministic timing measurements apply to both simulation models. A full run writes timing replicates to each network’s timings.csv file. These machine-dependent results use the direct graph backend and include extraction. They cannot establish the original hardware speed ratios.

## Interpretation

Agreement between independent implementations tests the mathematical reconstruction. It does not prove the identity of the lost program or the original files. The article supplies no trial-level outputs or exact arrays for Figures 3–4. Check the per-network scores, ties, source hashes and simulation conventions before using any result as a replication claim.


## Execution notes

All five offline test groups passed in a fresh Python 3.12 environment. For each real network, exhaustive enumeration of closed intents yielded exactly the same cliques, accepted bridges and rejected pairs as the direct graph implementation. The historical Concepts package was tested on small graphs. Full network checks used the independent row intersection method. Timing runs shared the host with other computations and should be treated as indicative.
