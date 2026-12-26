# Cross-Face centrality | Reconstruction blueprint

**Implementation specification**  
M. H. Ibrahim, R. Missaoui and J. Vaillancourt, [Cross-Face Centrality: A New Measure for Identifying Key Nodes in Networks Based on Formal Concept Analysis](https://doi.org/10.1109/ACCESS.2020.3038306), *IEEE Access* 8 (2020), 206901–206913. Source copy **Paper4.pdf**, 13 pages, CC BY 4.0. Section, equation, figure and table references below point to this article. The PDF ends with references and biographies. It contains no appendix.

**Reconstruction target.** Compute seven node scores on each complete input network, assess their agreement with simulated spreading, measure runtime and recover the top five nodes per method. Cross-Face is deterministic given the graph. Randomness enters through the spreading experiment. There are no learned layers, fitted weights, loss function or training stage.

**Evidence convention.** Numbered equations and published tables are transcribed from the article, with grouping and set delimiters standardized. *Derived* denotes a mathematical consequence or a check against a worked example. *Proposed* denotes a decision open to revision. Published targets will be kept separate from computed results.

## 1. Software and execution environment

| Component | Article, §IV-B, p. 206909 | Proposed reconstruction |
|---|---|---|
| Runtime | Python, version unspecified | Python 3.12 |
| Graph processing | Extensions to NetworkX, version unspecified | NetworkX 3.x for graph I/O, shortest paths, core decomposition, eigenvector and clique routines |
| Formal concept analysis | Sebastian Bank’s Concepts **0.7.11**, footnote 5 | Test this exact release in an isolated environment. Record any compatibility change. Keep an independent closure-based check for small graphs. |
| Numerical analysis | Unspecified | NumPy for arrays and seeded simulation, SciPy for optional rank diagnostics, Matplotlib for plots, PyYAML for configuration, pytest for tests |
| Machine | Intel Core i7 at 2.6 GHz, 16 GB RAM, macOS Mojave | CPU, one benchmark worker, record OS, processor, memory, thread settings and resolved package versions |

The tested environment uses Python 3.12 and requirements.txt. No GPU framework is required. Learning rate, optimizer, batch size, epochs, regularization, validation and early stopping are inapplicable.

## 2. Data pipeline

### Published network fingerprints

Table 2, p. 206908. Columns after edge count give mean degree, mean clustering, mean shortest path length and density **as printed**. The final column is a separate arithmetic check for a simple undirected graph.

| Dataset and node relation | $n$ | $m$ | $\Phi$ | $\Psi$ | $\Omega$ | $\Theta$ | Derived $2m/[n(n-1)]$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Email, university users exchanging mail | 1133 | 5451 | 9.62 | 0.22 | 3.61 | 0.09 | 0.00850 |
| Netscience, network scientists coauthoring papers | 1589 | 2742 | 3.45 | 0.88 | 5.82 | 0.02 | 0.00217 |
| USAir97, airports linked by routes | 332 | 2126 | 12.80 | 0.75 | 2.74 | 0.38 | 0.03869 |
| Jazz musicians, musicians playing together | 198 | 2742 | 27.70 | 0.63 | 2.21 | 0.141 | 0.14059 |

**Provenance.** §IV-A and footnote 4 point to the [Newman collection](http://www-personal.umich.edu/~mejn/netdata/) and [Gephi datasets](https://github.com/gephi/gephi/wiki/Datasets). References [21–23] identify Guimerà et al., Newman, and Rossi & Ahmed’s Network Repository. Reference [24] describes political books despite its use for Jazz. Exact archives, node mappings, file versions and checksums are absent. See [data sources](data/README.md) for the archives used here.

**Proposed processing order**

1. Preserve the original file, checksum, source, node list, labels and order. Accept GML, Pajek or edge lists with optional node files. Keep an explicit mapping between external IDs and contiguous array indices. Never assume that the file’s first row identifies node 1.
2. Create a simple undirected graph. Collapse repeated and reversed edges, drop self-loops, use binary adjacency, retain isolates. Log each transformation, including ignored weights and direction. Flag unexpected input types.
3. Validate node and edge counts before running experiments. Report component sizes, $2m/n$, mean local clustering with and without low-degree nodes, density and path statistics. For disconnected graphs report reachable-pair mean and largest-component mean separately. Investigate discrepancies without altering edges to match rounded statistics.
4. Use all nodes for scoring and spreading. No train, validation or test partition, labels, node features or negative sampling. A largest-component run is a separate sensitivity analysis.
5. Create the reflexive FCA context only for concept extraction. Keep the original graph loop-free for centralities, statistics and simulation.

| Proposed name | Shape or type | Meaning |
|---|---|---|
| node_ids, edges | $(n,)$, $(m,2)$ | External IDs and unique undirected pairs |
| adj, context | $(n,n)$ each, Boolean | Ordinary adjacency and Eq. (8) incidence |
| concepts, upper | Variable-length sets | Extent/intent pairs and immediate upper covers |
| clique_hits, bridge_hits | $(n,)$ each, integer | Per-node memberships |
| scores | $(n,7)$ | CF, degree, betweenness, closeness, eigenvector, k-shell, Heatmap |
| state, spread | $(n,)$ per trial, $(10,n)$ after averaging | Node state and mean influence by probability and seed node |
| tau, timings | $(10,7)$ and $(7,R_t)$ per network | Agreement and benchmark replicates |

## 3. Method and equation map

### 3.1 Formal concepts and covers

Sections II-A–B, pp. 206903–206904. Write $\Upsilon=(G,I)$ for the graph, with nodes $G$ and edges $I$. A clique is pairwise adjacent. A cut-edge increases the component count on deletion. A local bridge has no common neighbor and deletion raises endpoint distance above two, possibly to infinity. A face bridge has an additional FCA condition.

For context $K=(G,M,I)$, map $A$ to **extent**, $B$ to **intent**, primes to **derive**, double primes to **closure**. In this paragraph $I$ denotes incidence.

$$
A'=\{m\in M\mid\forall g\in A,\ (g,m)\in I\},\qquad
B'=\{g\in G\mid\forall m\in B,\ (g,m)\in I\}.
$$

A concept $c=(A,B)$ satisfies $A'=B,\ B'=A,\ A''=A,\ B''=B$. Use $C(K)$ for **concepts** and $L(K)=(C,\preceq)$ for **lattice**.

**(1) Partial order** · **is_below**

$$
c_1\preceq c_2\iff A_1\subseteq A_2\iff B_1\supseteq B_2. \tag{1}
$$

**(2)–(3) Immediate cover** · **upper[c1]**. The printed weak inclusions require excluding both endpoints as intermediates. Write $\prec$ for the immediate cover relation.

$$
c_1\prec c_2\iff c_1\preceq c_2,\quad c_1\ne c_2,\quad
\nexists c_3\notin\{c_1,c_2\}:\ c_1\preceq c_3\preceq c_2. \tag{2}
$$

$$
A_1\subseteq A_3\subseteq A_2\iff B_1\supseteq B_3\supseteq B_2. \tag{3}
$$

Definition 10 gives **face** $f(c,c_u)=B\setminus B_u$ for $c_u\in U(c)$. Compute covers in the full lattice before filtering symmetric concepts. A required cover may itself be asymmetric.

### 3.2 Comparison measures

Sections II-C and IV-B. Let $a_{ij}$ or $I_{ij}$ denote **adj**, $d$ shortest-path distance, $F_i=\sum_jd(g_i,g_j)$ **farness**, and $\sigma_{jk}$ the number of shortest paths between $j,k$, of which $\sigma_{jk}(i)$ traverse $i$ internally.

$$
D_c(g_i)=\sum_{g_j\in G}I_{ij}. \tag{4}
$$

$$
C_c(g_i)=\frac{1}{\sum_{g_j\in G}d(g_i,g_j)}. \tag{5}
$$

$$
B_c(g_i)=\sum_{\substack{g_j\ne g_k\ne g_i\\g_j,g_k,g_i\in G}}
\frac{\sigma_{g_jg_k}(g_i)}{\sigma_{g_jg_k}}. \tag{6}
$$

$$
EV_c(g_i)=\frac{1}{\lambda}\sum_{g_j\in G}a_{g_ig_j}EV_c(g_j),\qquad\lambda\ne0. \tag{7}
$$

$$
H_c(g_i)=\sum_{g_j\in G}d(g_i,g_j)-
\frac{\sum_{g_j\in G}a_{g_ig_j}\sum_{k=1}^{|G|}d(g_j,g_k)}
{\sum_{g_j\in G}a_{g_ig_j}}. \tag{14}
$$

| Output | Execution convention |
|---|---|
| degree | Raw neighbor count, with a separate normalized display |
| closeness | Reciprocal farness on connected graphs. For disconnected inputs retain a literal infinite-distance diagnostic and use the proposed reachable adjustment below. |
| betweenness | Exclude endpoints and unreachable pairs. Count ordered pairs for Eq. (6), retain normalized undirected scores for Table 4. |
| eigenvector | Principal nonnegative vector, unit Euclidean norm. Proposed all-ones initialization, tolerance $10^{-8}$, 1,000 iterations maximum. Report convergence failures. |
| k_shell | §IV-B has no numbered formula. Repeatedly peel vertices of degree below increasing $k$, updating degrees. Assign the largest surviving core index, zero for isolates. |
| heatmap | $F_i-\operatorname{mean}_{j\in N(i)}F_j$. Preserve the printed sign. Compare ascending and descending ranking because orientation is unspecified. |

**Proposed disconnected convention.** For $r_i$ reachable other nodes use $F_i^{r}$ over those nodes, closeness $(r_i/(n-1))(r_i/F_i^{r})$ for ranking, and component-local $F_i^{r}$ in Heatmap. Assign zero to isolates for these two scores. Also retain Eq. (5) values on connected graphs. Use ascending Heatmap first, since lower farness relative to neighbors yields a more negative score. Report the reversed result separately.

### 3.3 Cross-Face

Sections III-A–C, pp. 206905–206908. **context** implements $\widetilde K=(G,G,I)$ with $M=G$.

$$
\widetilde K_{ij}=
\begin{cases}
1 &(g_i,g_j)\in I,\ i\ne j,\\
1 &i=j,\\
0 &\text{otherwise}.
\end{cases}\tag{8}
$$

Build the lattice. Keep **symmetric** $\widetilde C=\{(A,B)\in C:A=B\}$, testing set equality. **cliques** $\widetilde C_{>2}$ contains symmetric concepts of size above two. **pairs** contains all size-two candidates. Size-one concepts contribute neither term.

**(9) Non-influential member** · **closure_check** for $g\in B_{\tilde c_i}$

$$
\forall\tilde c_j\in\widetilde C\setminus\{\tilde c_i\}
\text{ with }g\in B_{\tilde c_j},\quad
(B_{\tilde c_j}\setminus\{g\})''=B_{\tilde c_j}. \tag{9}
$$

**(10) Face intersection** · **common_face**. Use the original context for closure.

$$
g\in\bigcap_{c_u\in U(\tilde c)}f(\tilde c,c_u)
\implies (B_{\tilde c_j}\setminus\{g\})''=B_{\tilde c_j}
\quad\forall\tilde c_j\in\widetilde C\setminus\{\tilde c\}
\text{ with }g\in B_{\tilde c_j}. \tag{10}
$$

**(11)–(12) Face-bridge test** · **is_face_bridge**, restricted to symmetric pairs

$$
\bigcap_{c_d\in U(\tilde c)} f(\tilde c,c_d)=\varnothing. \tag{11}
$$

$$
\mathbf 1_{\tilde c}=\begin{cases}1&|U(\tilde c)|=2,\\0&\text{otherwise}.\end{cases}\tag{12}
$$

Use Eq. (12) in execution. For zero covers reject the pair, including the graph consisting of one edge. Check Eq. (11) with intersection initialized to the pair. Define **bridges** $\widetilde C_{=2}$ as the accepted pairs, following Algorithm 1 line 13.

**(13) Score** · **cf_raw**

$$
CF_c(g)=
\frac{|\{\tilde c\in\widetilde C_{>2}\mid g\in A_{\tilde c}\}|}{|\widetilde C_{>2}|}
+
\frac{|\{\tilde c\in\widetilde C_{=2}\mid g\in A_{\tilde c},\ \mathbf1_{\tilde c}=1\}|}{|\widetilde C_{=2}|}.
\tag{13}
$$

**Algorithm 1, line by line**

1. Lines 1–4 allocate **cf_raw** and reset **count1**, **count2**, **n_cliques**, **n_bridges** for each $g_i$.
2. Lines 5–11 scan symmetric concepts. Increment **n_cliques** for each size above two. Increment **count1** when $g_i$ belongs.
3. Lines 12–18 increment **n_bridges** only for size two passing Eq. (12). Increment **count2** for membership.
4. Lines 19–21 add the two fractions, save the result and return all scores. Proposed zero contribution for a missing family. Rank descending while retaining ties. Each term lies in $[0,1]$, the sum in $[0,2]$.

**Derived alternative for scale.** For a clique $Q$, $Q'$ is the intersection of its members’ closed neighborhoods. It equals $Q$ exactly when no external vertex extends that clique. Thus symmetric concepts correspond to inclusion-maximal cliques. Counting every subclique would overcount. A maximal pair has no common external neighbor. Each endpoint has a closed singleton intent exactly when it has an additional neighbor, since that neighbor excludes the opposite endpoint from the singleton closure. Both singleton intents are immediate upper covers precisely when both endpoint degrees exceed one. This gives a direct graph implementation of Eq. (12).

**Proposed verification.** Keep a full FCA reference and compare symmetric sets, bridge decisions, counts and scores against maximal-clique enumeration plus the degree test on small graphs. Then allow a separate fast mode that updates **clique_hits** and **bridge_hits** once per membership. Label timings by backend. The article’s $O(n|\widetilde C|)$ time and $O(|\widetilde C|+n)$ space refer to its scoring loop with precomputed concepts. Account separately for extraction and stored memberships. Even a complete multipartite graph with $p$ groups of three has $3^p$ maximal cliques by choosing one vertex per group, so do not rely on a linear bound.

## 4. Experimental protocol and verification targets

### Experiment I · Ranking agreement

**Reported** (§IV-B–C, Fig. 3). For each graph compute all seven rankings. Start a separate spreading process from each node, with all others susceptible. An infected node can infect susceptible neighbors with probability $\beta$. Evaluate at $t=10$ for $\beta=b/100,\ b=1,\ldots,10$. The authors focus on early influence and explicitly set aside the recovered state. They do not specify the transition schedule or number of repetitions.

**Reconstruction defaults**

| Parameter | Value and interpretation |
|---|---|
| simulation_mode | Persistent infection without recovery over the ten steps, an SI interpretation of the description. Also test a one-step infectious period followed by permanent recovery as a separate SIR variant. |
| update | Synchronous. Each infected–susceptible edge gets one independent attempt per step. New infections transmit starting next step. |
| trials, random_seed | 1,000 trials per starting node and probability, master seed 42. Use independent reproducible streams indexed by dataset, probability, source and replicate. |
| influence | Mean number ever infected through step 10, including the seed. Save standard errors and the fraction of all nodes reached. Reuse one influence vector for every method at a given graph and probability. |
| ties | Preserve equal scores for correlation. Resolve display order by ascending original numeric ID, then stable text ID where needed. Save full tie groups at the top-five cutoff. |

For $R$ trials, proposed **spread** $y_i=R^{-1}\sum_{r=1}^R |E_{i,r}(10)|$, where $E$ is the set ever infected. Record the actual model in output. Pair each node’s consistently oriented score $x_i$ with its own $y_i$ in $L=\{(x_i,y_i)\}_{i=1}^n$. Never correlate independently sorted score arrays.

For $i<j$, let $s_{ij}=(x_i-x_j)(y_i-y_j)$. **n_concordant** counts positive values and **n_discordant** counts negative values. Ties in either coordinate contribute zero to the numerator while remaining in the denominator.

$$
\tau=\frac{2(n_c-n_d)}{n(n-1)}. \tag{15}
$$

This is Kendall’s $\tau_a$. Report undefined for $n<2$. Keep any $\tau_b$ diagnostic separate. Check $|\tau_a|\le 1-T_x/\binom n2$ where $T_x$ counts tied score pairs. This detects incompatibility between plotted correlations and the literal tie convention.

**Output.** Export 280 graph–probability–method observations with pair counts and a four-panel line plot in Email, Netscience, USAir97, Jazz order. Match Fig. 3’s blue dash-dot CF, red dashed closeness, magenta betweenness, green eigenvector, black degree, yellow Heatmap and cyan k-shell. Compare against the reported trend of CF leading on three networks and competing with eigenvector on Email. Figure 3 supplies curves without exact numerical arrays. Report discrepancies without tuning the simulation to force agreement.

### Experiment II · Runtime

Equation (16), §IV-C and Fig. 4 define **mean_seconds_per_node** for per-node centrality times **node_seconds** $t_i$.

$$
\xi=\frac{\sum_{g_i\in G}t_i}{n}. \tag{16}
$$

Proposed benchmark with one warm-up and $R_t=5$ measured repetitions using a monotonic high-resolution clock. Record individual times where meaningful. For whole-graph calls record total seconds and amortized seconds per node, explicitly labeled. Separate context construction, concept extraction, cover filtering and scoring. Report both scoring-only and end-to-end centrality times. Include required preprocessing for every baseline in end-to-end comparisons. Exclude file I/O, simulation and plotting. Save every replicate and summarize mean and standard deviation.

Render four bar panels in the original graph order. Use CF, closeness, betweenness, degree, k-shell, eigenvector and Heatmap in that order. Figure 4 gives seconds graphically, without exact observations or a clear preprocessing boundary. Compare relative timing and scope. Hardware-specific speed ratios are descriptive targets.

### Experiment III · Top-five node identities

Table 3, p. 206912, transcribed by rank from first to fifth. Compare ordered matches, set overlap and ties using original IDs. Report differing ranks and mapping issues. The article presents top-five lists for Q3 without defining another correlation coefficient.

| Measure | Email | Netscience | USAir97 | Jazz |
|---|---|---|---|---|
| Cross-Face | 105, 333, 23, 16, 76 | 78, 281, 150, 516, 301 | 118, 261, 255, 201, 152 | 60, 136, 132, 168, 108 |
| Betweenness | 333, 105, 23, 578, 76 | 78, 150, 516, 281, 216 | 118, 8, 261, 201, 47 | 136, 153, 60, 149, 168 |
| Closeness | 333, 23, 105, 42, 41 | 78, 281, 150, 756, 301 | 118, 261, 67, 255, 201 | 136, 60, 168, 70, 83 |
| Eigenvector | 105, 16, 196, 204, 42 | 1429, 1430, 1431, 645, 1432 | 118, 261, 255, 182, 152 | 60, 132, 136, 168, 108 |
| Degree | 105, 333, 16, 23, 42 | 33, 34, 78, 54, 294 | 118, 261, 255, 152, 182 | 136, 60, 132, 168, 70 |
| k-shell | 299, 389, 434, 552, 571 | 78, 54, 33, 150, 756 | 118, 261, 67, 201, 230 | 60, 132, 168, 33, 100 |
| Heatmap | 512, 23, 100, 219, 41 | 78, 281, 150, 301, 756 | 118, 261, 100, 255, 201 | 136, 60, 149, 70, 83 |

### Two deterministic checks before real data

**Figures 1–2 and Table 1.** Build the union of complete graphs on $\{1,2,5\}$, $\{1,4,5\}$, $\{6,7,8\}$ and $\{9,10,11,12\}$. Add $(2,3),(3,6),(4,9),(6,9),(7,13)$. This gives 13 nodes, 19 edges and a $13\times13$ context with 51 ones including the diagonal. Recreate the graph, context and lattice with symmetric concepts highlighted.

Expect four maximal cliques above size two, five maximal pairs and four accepted bridges. The pair $\{7,13\}$ has only one face, $\{13\}$. The pair $\{3,6\}$ has faces $\{3\}$ and $\{6\}$. Derived raw scores below reproduce the Figure 2 rank groups.

| Nodes | Clique hits | Bridge hits | Eq. (13) |
|---|---:|---:|---:|
| 6, 9 | 1 | 2 | 0.75 |
| 1, 5 | 2 | 0 | 0.50 |
| 2, 4 | 1 | 1 | 0.50 |
| 3 | 0 | 2 | 0.50 |
| 7, 8, 10, 11, 12 | 1 | 0 | 0.25 |
| 13 | 0 | 0 | 0 |

**Figure 5 and Table 4.** Build triangles $\{1,2,4\}$, $\{2,3,4\}$, $\{7,8,10\}$ and $\{8,9,10\}$. Add $(1,5),(3,5),(5,6),(6,7),(6,9)$. Expect 10 nodes, 15 edges, four triangles and five face bridges. Every node has degree three.

| Nodes | Table 4 degree | Closeness | Betweenness | Eigenvector | Table 4 CF | Derived Eq. (13) |
|---|---:|---:|---:|---:|---:|---:|
| 1, 3, 7, 9 | 0.33 | 42.9 | 0.167 | 0.32 | 0.225 | 0.45 |
| 2, 4, 8, 10 | 0.33 | 34.6 | 0.009 | 0.32 | 0.250 | 0.50 |
| 5, 6 | 0.33 | 52.9 | 0.565 | 0.32 | 0.300 | 0.60 |

**Derived display convention.** Use $D_c/(n-1)$, $100(n-1)C_c$, ordered $B_c/[(n-1)(n-2)]$, unit-norm eigenvector and **cf_table4** $=CF_c/2$. For example, node 5 participates in three of five bridges and zero triangles, so its raw score is $3/5=0.60$. The table prints $0.30$. Keep both values and compare at the published precision. Scaling by one half preserves the ordering.

## 5. Open decisions and verification plan

| Issue | Proposed decision | Consequence |
|---|---|---|
| Missing original files and ID conventions | Validate statistics and preserve raw IDs, obtain exact archives if available | Matching graph size alone cannot establish top-five identity |
| First three density values in Table 2 | Show printed and computed columns side by side | Preserve discrepancies for review |
| SIR recovery, exposure schedule, trial count, seed and influence definition | Persistent infection, synchronous updates, 1,000 trials, seed 42, cumulative reach, plus separate recovery sensitivity run | Figure 3 remains an empirical reconstruction |
| Disconnected distances, Heatmap direction and ranking ties | Use the explicit conventions in §§3–4 and export alternatives | Rankings and agreement can change |
| Empty denominator and Table 4 scaling | Zero for absent terms, raw Eq. (13) plus half-scale display | Handle sparse or complete graphs consistently |
| Timing scope and software versions | Separate extraction and scoring, record full environment and repetitions | Avoid attributing preprocessing savings to centrality itself |

### Module responsibilities

- **requirements.txt and config.yaml** will record dependencies, paths, graph policies, model choices, random streams, benchmark settings and output locations.
- **src/dataset.py** will load networks, validate fingerprints and generate deterministic fixtures and seeded synthetic graphs with specified $n,m$.
- **src/model.py** will implement Eqs. (1)–(14), both extraction paths and the six baselines with equation-linked docstrings.
- **src/train.py** will orchestrate scoring and spreading, log run metadata and checkpoint completed graph, probability and source blocks for reproducible restart.
- **src/evaluate.py** will implement Eqs. (15)–(16), export tables and figures, and compare computed results with separately stored published targets.
- **test_pipeline.py** will exercise both toy graphs and synthetic data. Check singleton, single-edge, triangle, path, four-cycle and disconnected cases, equalities between backends, score bounds, tie handling, deterministic restarts and plot creation. Verify $\tau_a=1,-1,0$ for strictly matching, reversed and all-tied inputs. At $\beta=0$ only the seed is reached. At $\beta=1$ all nodes within ten hops are reached. Use reduced repetitions for smoke tests and validate full benchmark dimensions separately.
- **README.md** will explain installation, dataset provenance, smoke tests, full execution, resource costs and remaining differences from publication.
