# Data sources

Run `python -m src.dataset` from the repository root. The loader downloads one ZIP per network, checks the SHA-256 digest in config.yaml and extracts only the selected data member. The files remain local. Original archive terms and attribution requirements apply. The repository omits the raw network files.

| Network | Source | Member and node IDs |
|---|---|---|
| Email | [Àlex Arenas, URV](https://deim.urv.cat/~alexandre.arenas/data/xarxes/email.zip) | email.txt, first two integer columns, IDs 1–1133 |
| Netscience | [M. E. J. Newman, University of Michigan](https://websites.umich.edu/mejn/netdata/netscience.zip) | netscience.gml, numeric GML IDs 0–1588, including isolates |
| USAir97 | [Network Repository](https://nrvis.com/download/data/misc/USAir97.zip) | USAir97.mtx, one-based, weighted symmetric coordinate input |
| Jazz | [Àlex Arenas, URV](https://deim.urv.cat/~alexandre.arenas/data/xarxes/jazz.zip) | jazz.net, one-based Pajek edge section |

Manual fallback: download the ZIP links and extract these four members here. Compare their SHA-256 values with the digest field for each network in reference/dashboard.json. A checksum change deserves investigation. Do not adjust the data to force a published rank.

**Attribution.** See the Cross-Face article §IV-A, [21–23]. Cite R. Guimerà et al., “Self-similar community structure in a network of human interactions,” Physical Review E 68, 065103 (2003), M. E. J. Newman, “Finding community structure in networks using the eigenvectors of matrices,” Physical Review E 74, 036104 (2006), and R. A. Rossi and N. K. Ahmed, “The Network Data Repository with Interactive Graph Analytics and Visualization,” AAAI (2015). The Jazz archive is identified here by its actual source. Reference [24] in the supplied paper concerns a different network.

The simple graph projection discards weight magnitudes, repeated edges and loops. Email has 5,451 duplicate edges and one loop. Jazz has 2,742 duplicate edges. Netscience contains 396 components. The loader checks graph dimensions before execution.
