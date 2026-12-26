# Cross-Face dashboard

## Windows and VS Code

Open the repository root in VS Code. Paper presets and example_edges.csv work offline. For live runs on the four real networks, run the data setup below.

Double-click Start_CrossFace.cmd. Alternatively open a PowerShell terminal in that folder and run

~~~powershell
.\.venv\Scripts\python.exe dashboard.py
~~~

With a fresh clone, install Python 3.12 and run these two commands once before launching the dashboard.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

For the real networks, run .\.venv\Scripts\python.exe -m src.dataset once, or follow the [manual data instructions](data/README.md). Keep the terminal open. If the browser does not open, copy the printed 127.0.0.1 address into the browser. Stop with Ctrl+C. The default port is assigned automatically. On other platforms run python dashboard.py from your environment.

## Choose a view

- **Paper preset.** Start with Email and β = 0.03. Select any of four datasets and one of ten β values from 0.01 to 0.10. Switch the comparison curve or select a plotted point. Returning to matching settings automatically loads the paper snapshot, even when the dataset changes. Neither simulation nor centrality runs on this path. Open the original panel beneath Benchmarks to check the plotted estimates.
- **Custom run.** For a quick test choose Jazz, change trials to 25 and click Run. This recalculates the centralities and simulates the chosen β from every source. SI allows repeated attempts. SIR permits one infectious step. The first live run can take longer while Numba compiles. A single local server handles one calculation at a time. The dashboard shows previous results while changes are pending.
- **Own graph.** Choose Upload edge list and open a CSV with two columns of nonnegative integer IDs, optionally headed source,target. Uploads are processed locally as undirected, unweighted edges. The limits are 5–300 vertices, 1,500 edges, maximum core number 12 and 120 KB. A sample is provided in example_edges.csv.
- **Offline viewer.** Open dashboard.html directly to explore the paper, or use the standalone HTML file. Python is required for live computations.
- **Exports.** Export CSV includes each method, source, correlation and top five IDs. Save run downloads JSON. Node CSV is available after a calculation. History keeps the last 30 results in the current tab. Reopening a CSV run from history does not restore the original uploaded file.

## Reading the results

The exact Table 3 IDs and the original Figure 3 panels come from M. H. Ibrahim, R. Missaoui and J. Vaillancourt, Cross-Face Centrality, IEEE Access 8 (2020), 206901–206913, https://doi.org/10.1109/ACCESS.2020.3038306 (CC BY 4.0). The paper supplies plotted curves without underlying numeric arrays. Approximate readings rounded to two decimals are stored in reference/figure3_estimates.csv. Values marked ≈ are estimates. The paper does not specify the random seed, number of trials or a complete recovery rule. The preset uses 42, 1000 and SI as matching conventions. Select a β value in Benchmarks to load its preset for the current dataset.

The computed statistic is Kendall τ-a from Eq. 15, including ties in the denominator. The separate illustrative index maps −1 to 85 and +1 to 94 points using 85 + 4.5 × (τ + 1). It cannot be interpreted as accuracy. Charts and rankings use the original scores. The graph displays a small induced neighborhood from the actual network. Full-graph scores determine the ranks. The live run may disagree with the publication, including for settings close to the reference. See BLUEPRINT.md and the project README for reconstruction choices.

## Verification

Run python -m pytest test_dashboard.py test_pipeline.py -q in the complete project. The paper snapshot is in reference/dashboard.json. To rebuild it from the CSV files and figure panels, run python -c "import dashboard as d; d.build_catalog()" and restart. To refresh the standalone HTML after rebuilding, run python -c "import dashboard as d; d.ROOT.joinpath('dashboard.html').write_text(d.html_page(True), encoding='utf8')".
