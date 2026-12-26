"""Early spreading, §IV-B. One deterministic RNG stream per starting node and beta."""
from pathlib import Path
import hashlib
import logging
import os
import networkx as nx
import numpy as np
from numba import njit, prange, set_num_threads, config as nc


@njit(parallel=True, cache=True)
def simulate(ptr, indices, seeds, start, beta, steps, trials, recover):
    n = len(ptr)-1
    result = np.zeros((len(seeds), 2))
    for k in prange(len(seeds)):
        np.random.seed(seeds[k])
        seen = np.zeros(n, np.int64)
        queue = np.empty(n, np.int64)
        total = 0.
        squared = 0.
        for trial in range(1,trials+1):
            queue[0] = start+k
            seen[start+k] = trial
            first, end = 0, 1
            for _ in range(steps):
                previous = end
                for pos in range(first, previous):
                    u = queue[pos]
                    for j in range(ptr[u],ptr[u+1]):
                        v = indices[j]
                        if seen[v] != trial and np.random.random() < beta:
                            seen[v] = trial
                            queue[end] = v
                            end += 1
                if end == n or (recover and end == previous):
                    break
                if recover:
                    first = previous
            total += end
            squared += end*end
        result[k,0] = total/trials
        result[k,1] = (max(0.,squared-total*total/trials)/(trials*(trials-1)))**0.5
    return result


def spreading(g, name, cfg, folder):
    """Resume atomic blocks only for the same topology, IDs and simulation settings."""
    if cfg['simulation'] not in ('si','sir') or cfg['trials'] < 2:
        raise ValueError('Use si or sir and at least two trials')
    set_num_threads(min(nc.NUMBA_NUM_THREADS,cfg['workers']))
    matrix = nx.to_scipy_sparse_array(g, nodelist=sorted(g), weight=None, format='csr')
    matrix.sort_indices()
    key = [cfg[x] for x in ('seed','steps','trials','simulation')]
    digest = hashlib.sha256(repr((name,sorted(g),key)).encode()+matrix.indices.tobytes()
                            +matrix.indptr.tobytes()+Path(__file__).read_bytes()).hexdigest()
    cache = folder/'checkpoints'/digest
    cache.mkdir(parents=True,exist_ok=True)
    tag = int(hashlib.sha256(name.encode()).hexdigest()[:8],16)
    blocks = []
    for b in cfg['beta_percent']:
        if not 0 <= b <= 100:
            raise ValueError('Probability outside [0,1]')
        seeds = np.random.SeedSequence([cfg['seed'],tag,b]).generate_state(len(g))
        out = np.zeros((len(g),2))
        for i in range(0,len(g),cfg['block']):
            j = min(len(g),i+cfg['block'])
            path = cache/f'{b}_{i}_{j}.npy'
            if path.exists():
                out[i:j] = np.load(path)
            else:
                out[i:j] = simulate(matrix.indptr,matrix.indices,seeds[i:j],i,b/100,
                                    cfg['steps'],cfg['trials'],cfg['simulation']=='sir')
                tmp = path.with_suffix('.tmp.npy')
                np.save(tmp,out[i:j])
                os.replace(tmp,path)
        logging.info('%s beta=%.2f mean reach %.3f',name,b/100,out[:,0].mean())
        blocks.append(out)
    return np.stack(blocks)
