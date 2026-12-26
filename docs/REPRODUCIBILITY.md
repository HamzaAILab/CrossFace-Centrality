# Cross-Face centrality

Reconstruction of [M. H. Ibrahim, R. Missaoui and J. Vaillancourt, *Cross-Face Centrality: A New Measure for Identifying Key Nodes in Networks Based on Formal Concept Analysis*, IEEE Access 8, 206901–206913 (2020)](https://doi.org/10.1109/ACCESS.2020.3038306).

This repository implements the published equations, recreates the toy examples and runs the three experiments with explicit simulation assumptions. It is a new implementation. The original source, exact data snapshots, trial logs and seeds were unavailable. See [BLUEPRINT.md](../BLUEPRINT.md) for the mathematical specification and [data/README.md](../data/README.md) for source links.

## Start in Windows or VS Code

Extract the entire ZIP, open the folder containing this file and use a PowerShell terminal. Use 64-bit Python 3.12. The commands call the virtual environment directly and do not require activation.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_pipeline.py
~~~

If the Python launcher is absent, replace the first command with `python -m venv .venv` after checking `python --version`. Select the virtual environment as the VS Code interpreter. If Windows opens the Microsoft Store, install Python 3.12 and use the Python launcher. The exact environment tested was Linux x86-64 with CPython 3.12.16.

On macOS or Linux use these equivalents.

~~~bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python test_pipeline.py
~~~

The five test groups run offline after installation. The first call may compile the Numba simulation kernel. A separate Graphviz installation is optional. When the dot executable is available the program also renders lattice.png. Otherwise lattice.dot remains available.

## Run the experiments

In the commands below, `python` means the virtual environment interpreter. In PowerShell use `.\.venv\Scripts\python.exe` or activate your environment first.

**One command** downloads and checks the four archives, computes all seven centralities, runs both spreading models, verifies the extraction, and writes the comparison report and figures.

~~~bash
python reproduce.py --fetch
~~~

For a short real-network check use `python reproduce.py --fetch --trials 10 --out quick`. For the full experiment after downloading use `python reproduce.py`. The default output is runs/REPORT.md with runs/results for persistent infection and runs/sensitivity for one-step recovery. The two modes share the same centralities and timing measurements. The quick run has higher Monte Carlo uncertainty.

**Individual stages** offer finer control. Run commands from the project root.

~~~bash
python -m src.dataset
python -m src.train --out results
python -m src.verify --out results
python -m src.evaluate --out results
python -m src.train --simulation sir --out sensitivity
python -m src.evaluate --out sensitivity
python -m src.report
~~~

For a small offline demonstration, no real data are needed.

~~~bash
python -m src.train --networks Toy1 Toy5 --trials 25 --out demo
python -m src.evaluate --out demo
~~~

For one network use `python -m src.train --networks Jazz --out jazz` followed by `python -m src.evaluate --out jazz`. For scoring only, add `--stage scores`. Use `--stage spread` with the same configuration to fill in simulation outputs before evaluation. Use separate output directories for different configurations. The report command expects both complete four-network runs.

## Reproducibility details

- All settings live in config.yaml. The loader keeps numeric file IDs, simplifies each graph and checks node and edge counts. Only the FCA context includes diagonal ones. No training split or optimizer is involved.
- The fast backend enumerates maximal cliques. A size-two maximal clique is accepted when each endpoint has another neighbor. The independent audit enumerates all closed intents by row intersections and checks exact set equality. For the explicit lattice use backend `fca` on small graphs. The original Concepts 0.7.11 import requires a temporary collections.MutableSet compatibility alias. The optional `python -m src.verify Netscience --legacy` also constructs the entire legacy lattice, which can require considerable time and memory.
- Equation (13) adds the share of maximal cliques above size two and the share of accepted face bridges containing the node. Missing terms contribute zero. The Table 4 exporter divides by two to recover the published scale. A global factor cannot change the rankings.
- Beta runs from 0.01 to 0.10 in steps of 0.01. Each trial starts from one node. Infection advances synchronously for ten steps. SI allows repeated attempts and SIR gives one infectious step. Both count all nodes ever infected, including the seed. No model parameters were fitted to the paper. Standard errors use the sample variance of individual reach counts.
- The master seed is 42. Each graph, probability and source has a deterministic stream. Trial draws follow consecutively within that stream. The default 1,000 trials for each of 3,252 nodes and ten probabilities give 32,520,000 trials per model. The workers setting controls simulation threads. Rerunning a command resumes completed source blocks. The checkpoint key includes the topology, external IDs, simulation parameters and simulation source bytes. Keep interrupted runs in the same folder. Avoid concurrent writers to the same folder.
- Eq. (5) uses reciprocal farness for a connected graph. Netscience uses reachable farness adjusted by the reachable fraction. Heatmap uses component-local farness and ascending values. Its opposite direction is reported alongside it. Betweenness uses ordered pairs, eigenvector uses unit norm and k-shell uses core number. Table 4 has separate display scalings. Numeric IDs break ties for display only.
- The primary correlation is Eq. (15), Kendall τ-a. We recover the signed pair count from SciPy’s τ-b with the exact marginal tie counts, checked against direct enumeration. Missing τ-b on constant vectors is expected. The bound column gives the maximum possible τ-a for the observed centrality ties.
- Eq. (16) uses measured all-node wall time divided by the number of nodes. There is one warm-up and five timed repetitions per method. Timers exclude disk access, simulation and figures. CF includes extraction and also reports scoring separately. Run timing experiments on an idle machine for performance comparisons.

## Outputs

| File | Contents |
|---|---|
| REPORT.md | New measurements, ranking overlap and correlation bounds |
| table1.csv, figure1.png, figure2.png, lattice.dot | Thirteen-node example and FCA lattice |
| table2.csv, network/graph.json | Published and computed graph statistics, file hash and preprocessing |
| table3.csv | Computed and published top five, cutoff ties and overlap |
| table4.csv, figure5.png | Ten-node display-scale check |
| figure3.csv and PNG | Correlations, pair counts and four panels of curves |
| figure4.csv and PNG | Measured runtime summary, log-scale seconds per node |
| network/scores.csv | Raw centralities and per-node clique and bridge hits |
| network/spread.csv | Mean reach and standard error for each node and probability |
| network/timings.csv, network/audit.json | Timing replicates and optional verification results |

## Interpreting discrepancies

The deterministic examples agree with the published rankings and Table 4 display values. The four comparison methods degree, closeness, betweenness and eigenvector recover all four ordered top-five lists. Cross-Face, Heatmap and k-shell have differences. For example, Jazz has three accepted bridges. Node 17 belongs to two, giving a bridge contribution of 2/3. Node 60 belongs to 385 of 738 maximal cliques and zero face bridges, so its score is about 0.522. This explains one difference from Table 3 under the stated formula. The simulation never determines those rankings.

For Netscience the measured Cross-Face tie pattern bounds τ-a at 0.5733, below the published Figure 3b curve. Original rank processing or additional implementation details would be needed to reconcile the results. Figures 3–4 contain fresh measurements. No digitized or hard-coded curves are used.

## Project map

- src/dataset.py handles retrieval, graph cleaning, statistics and fixtures.
- src/model.py implements the lattice, independent intent audit, fast extraction and all seven centralities.
- src/spread.py implements checkpointed SI and SIR simulation.
- src/train.py orchestrates scoring and simulation. The name follows the requested repository layout.
- src/evaluate.py produces the tables and figures. src/verify.py audits the concept families. src/report.py compares the runs.
- reference/table3.csv contains only published targets. It is read during evaluation, after scores are computed.

The original article is CC BY 4.0. Its numerical targets and examples are attributed above. Dataset terms are separate.
