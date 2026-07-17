"""Random-walk and Poisson-process sample paths. Pure math, no manim.

Every function is seeded through np.random.default_rng(seed), so the same
call always produces the same path and a scene can rebuild any view of it.
"""

import numpy as np


def walk_path(n_steps, seed):
    """A fair ±1 walk under Donsker scaling: list of (t, x) with t = k/n and
    x = S_k/√n, for k = 0..n_steps. Coarser views of the same path are nested
    subsamples — e.g. path[::4] is the same walk seen at a quarter the rate."""
    rng = np.random.default_rng(seed)
    steps = rng.integers(0, 2, n_steps) * 2 - 1
    s = np.concatenate(([0], np.cumsum(steps)))
    scale = n_steps ** 0.5
    return [(k / n_steps, s[k] / scale) for k in range(n_steps + 1)]


def walker_positions(n_walkers, record_steps, seed):
    """n_walkers independent fair ±1 walks; returns one list of integer
    positions per value in record_steps (sorted ascending). The walks evolve
    incrementally, so each walker is the SAME walker across records — later
    snapshots continue from earlier ones, they are not resimulated."""
    rng = np.random.default_rng(seed)
    pos = np.zeros(n_walkers, dtype=int)
    records = []
    step = 0
    for target in sorted(record_steps):
        for _ in range(target - step):
            pos += rng.integers(0, 2, n_walkers) * 2 - 1
        step = target
        records.append([int(x) for x in pos])
    return records


def poisson_times(lam, t_max, seed):
    """Sorted arrival times of a Poisson(lam) process on [0, t_max], built
    from exponential gaps."""
    rng = np.random.default_rng(seed)
    times = []
    t = rng.exponential(1 / lam)
    while t <= t_max:
        times.append(float(t))
        t += rng.exponential(1 / lam)
    return times


def grid_events(times, n_cells, t_max):
    """Cut [0, t_max] into n_cells equal cells; return the sorted 0-based
    indices of the cells containing at least one arrival."""
    cells = {min(int(t / t_max * n_cells), n_cells - 1) for t in times}
    return sorted(cells)
