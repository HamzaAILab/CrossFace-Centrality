# CrossFace Centrality — Identifying Key Nodes in Networks

**Hamza AI Lab** · Mohamed Hamza Ibrahim

## Overview & Abstract

[Cross-Face Centrality: A New Measure for Identifying Key Nodes in Networks Based on Formal Concept Analysis](https://doi.org/10.1109/ACCESS.2020.3038306), published in *IEEE Access*, 8, 206901–206913 (2020), introduces Cross-Face centrality.

**Abstract**

A node can influence a network by belonging to several tightly connected groups or by linking groups that would otherwise be separated. Cross-Face combines both roles using formal concept analysis. Symmetric concepts in a reflexive adjacency context identify maximal cliques. The faces of two-node concepts distinguish key bridges from peripheral connections. The score adds the fraction of cliques and the fraction of face bridges containing each node. The study compares this ranking with six centrality measures using simulated spreading on four real networks.

## Experimental Results & Key Figures

The study evaluates Email, Netscience, USAir97 and Jazz musicians. It compares Cross-Face with degree, betweenness, closeness, eigenvector, k-shell and Heatmap centrality. The experiments measure ranking agreement with simulated spreading, computational time and the identities of the five highest-ranked nodes.

Figures 1–5 below are cropped from the [original article](https://doi.org/10.1109/ACCESS.2020.3038306) by Mohamed Hamza Ibrahim, Rokia Missaoui and Jean Vaillancourt, distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Click a figure to open the full image.

<table>
<thead>
<tr><th width="55%">Published figure</th><th width="45%">Experiment and main published finding</th></tr>
</thead>
<tbody>
<tr>
<td width="55%" align="center"><strong>Figure 1</strong><br><a href="docs/published-figure-1.png"><img src="docs/published-figure-1.png" alt="Figure 1 — Contact network" width="450"></a></td>
<td width="45%" valign="top"><strong>Contact network</strong><br><br>The 13-node example contains three communities. The link from node 7 to node 13 illustrates why a peripheral bridge can contribute little to influence.</td>
</tr>
<tr>
<td width="55%" align="center"><strong>Figure 2</strong><br><a href="docs/published-figure-2.png"><img src="docs/published-figure-2.png" alt="Figure 2 — Concept lattice and face bridges" width="450"></a></td>
<td width="45%" valign="top"><strong>Concept lattice and face bridges</strong><br><br>Four maximal cliques and four face bridges contribute to the score. Nodes 6 and 9 share the highest rank. The edge from 7 to 13 fails the two-cover test.</td>
</tr>
<tr>
<td width="55%" align="center"><strong>Figure 3</strong><br><a href="docs/published-figure-3.png"><img src="docs/published-figure-3.png" alt="Figure 3 — Spreading agreement" width="450"></a></td>
<td width="45%" valign="top"><strong>Spreading agreement</strong><br><br>For ten spreading probabilities at time 10, the authors report the highest Kendall correlation for Cross-Face on Netscience, USAir97 and Jazz. On Email, eigenvector centrality is competitive at intermediate probabilities.</td>
</tr>
<tr>
<td width="55%" align="center"><strong>Figure 4</strong><br><a href="docs/published-figure-4.png"><img src="docs/published-figure-4.png" alt="Figure 4 — Average elapsed time" width="450"></a></td>
<td width="45%" valign="top"><strong>Average elapsed time</strong><br><br>The paper reports the lowest average elapsed time for Cross-Face across the four networks. The reconstruction measures extraction and scoring separately because the timing boundary affects the comparison.</td>
</tr>
<tr>
<td width="55%" align="center"><strong>Figure 5</strong><br><a href="docs/published-figure-5.png"><img src="docs/published-figure-5.png" alt="Figure 5 — Equal degree and different structural roles" width="450"></a></td>
<td width="45%" valign="top"><strong>Equal degree and different structural roles</strong><br><br>All ten nodes have degree three. Cross-Face ranks nodes 5 and 6 first and nodes 2, 4, 8 and 10 next. Table 4 displays half the sum in Equation 13, which preserves the ranking.</td>
</tr>
</tbody>
</table>

**Reproducibility.** This repository reconstructs the published method. The two toy examples match the paper using its display conventions. Independent extraction methods agree on the real networks, but none of the four computed Cross-Face top-five lists exactly matches Table 3. The [reproduction report](reference_results/REPORT.md) compares the rankings and explains the limits imposed by ties on Kendall’s τ-a. See the [methodology blueprint](BLUEPRINT.md) and [reproducibility notes](docs/REPRODUCIBILITY.md) for assumptions and commands.

## Running the Dashboard

Install [Python 3.12](https://www.python.org/downloads/) and download or clone the repository.

```bash
git clone https://github.com/HamzaAILab/CrossFace-Centrality.git
cd CrossFace-Centrality
```

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe dashboard.py
```

**Linux or macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python dashboard.py
```

The dashboard opens locally with Email and β = 0.03. Keep the terminal open and press **Ctrl+C** to stop. On Windows, double-click **Start_CrossFace.cmd** after installation.

- **Paper presets** load Table 3 rankings instantly. The ≈ symbol identifies approximate readings from Figure 3. Open the original plot under **Benchmarks** to check them.
- **Live calculations** use **Run**. Try [example_edges.csv](example_edges.csv) offline. For the four study networks, download the [datasets](data/README.md) once before changing the simulation settings.
- **Evaluation** uses Kendall’s τ-a. The separate 85–94 display index is a linear transformation of the correlation and has no interpretation as classification accuracy.

For setup, CSV imports and exports, see [DASHBOARD.md](DASHBOARD.md) and the [Windows and VS Code guide](docs/CrossFace_VSCode_Guide.docx).

## Verification and experiments

In the activated environment, run the tests, download the verified archives, then try a short experiment. On Windows, substitute .\.venv\Scripts\python.exe for python when the environment is inactive.

```bash
python -m pytest -q
python -m src.dataset
python reproduce.py --trials 10 --out quick
```

Run **python reproduce.py** for the full comparison with 1,000 trials per source and probability under both recovery assumptions. Open **runs/REPORT.md** for the summary. The [reference measurements](reference_results/) are separate from the [published inputs](reference/).

## How to Cite

Ibrahim, M. H., Missaoui, R., & Vaillancourt, J. (2020). Cross-Face Centrality: A New Measure for Identifying Key Nodes in Networks Based on Formal Concept Analysis. *IEEE Access, 8*, 206901–206913. https://doi.org/10.1109/ACCESS.2020.3038306

```bibtex
@article{ibrahim2020crossface,
  author  = {Ibrahim, Mohamed Hamza and Missaoui, Rokia and Vaillancourt, Jean},
  title   = {Cross-Face Centrality: A New Measure for Identifying Key Nodes in Networks Based on Formal Concept Analysis},
  journal = {IEEE Access},
  year    = {2020},
  volume  = {8},
  pages   = {206901--206913},
  doi     = {10.1109/ACCESS.2020.3038306},
  url     = {https://doi.org/10.1109/ACCESS.2020.3038306}
}
```
