"""Numeric verification gate for lib/pmf.py, lib/charts.py, lib/walks.py.

Every claim a scene will animate gets checked here first, with printed
values — an animation of a wrong limit is worse than no animation.

    uv run python tests/verify_lib.py
"""

import sys
from math import exp, log, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.pmf import (
    bin_density,
    binomial,
    ecdf,
    exponential_cdf,
    exponential_pdf,
    gamma_pdf,
    geometric,
    gumbel_pdf,
    max_pdf,
    mean_var,
    negative_binomial,
    normal_pdf,
    random_walk_pmf,
    self_convolve,
    standardized_bars,
)
from lib.walks import grid_events, poisson_times, walk_path, walker_positions

FAILED = []


def check(name, ok):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        FAILED.append(name)


# 1. geometric -> exponential ---------------------------------------------
print("1. geometric -> exponential (dt = 1/16, lam = 1)")
dt = 1 / 16
p = dt                                   # p = lam*dt
ks = range(1, 81)                        # trials covering t in (0, 5]
probs = geometric(p, ks)
# trial k occupies ((k-1)dt, k*dt]; compare its density at the bin midpoint
err = max(abs(pk / dt - exp(-(k - 0.5) * dt))
          for k, pk in zip(ks, probs))
print(f"  sup |density - e^-t| over t in [0,5] = {err:.5f}")
check("geometric sup-err < 0.05", err < 0.05)

# 2. negative_binomial -> gamma -------------------------------------------
print("2. negative_binomial(r=3) -> gamma(3, 1) (dt = 1/16)")
ks = range(3, 1601)                      # t up to 100: all the mass
probs = negative_binomial(3, p, ks)
total = sum(probs)
err = max(abs(pk / dt - g) for pk, g
          in zip(probs, gamma_pdf(3, 1, [(k - 0.5) * dt for k in ks])))
print(f"  pmf sum = {total:.6f}")
print(f"  sup |density - gamma_pdf| = {err:.5f}")
check("negative_binomial pmf sums to 1", abs(total - 1) < 1e-9)
check("negative_binomial sup-err < 0.02", err < 0.02)

# 3. self_convolve + standardized_bars (CLT for a lattice pmf) -------------
print("3. self_convolve([0.5, 0.1, 0.4], 16) and standardized_bars")
base = [0.5, 0.1, 0.4]


def clt_err(n):
    pmf = self_convolve(base, n)
    mu, var = mean_var(range(len(pmf)), pmf)
    centers, w, dens = standardized_bars(pmf, mu, sqrt(var))
    return mu, var, max(abs(d - g) for d, g
                        in zip(dens, normal_pdf(0, 1, centers)))


mu, var, err16 = clt_err(16)
_, _, err8 = clt_err(8)
print(f"  mean = {mu:.4f}   (expect 14.4)")
print(f"  var  = {var:.4f}  (expect 14.24)")
print(f"  sup-err vs normal_pdf: n=16 -> {err16:.5f},  n=8 -> {err8:.5f}")
check("mean == 14.4", abs(mu - 14.4) < 1e-9)
check("var == 14.24", abs(var - 14.24) < 1e-9)
check("n=16 sup-err <= 0.02", err16 <= 0.02)
check("err decreases from n=8 to n=16", err16 < err8)

# 4. binomial(64, 0.5) standardized ----------------------------------------
print("4. binomial(64, 0.5) standardized_bars vs normal_pdf(0, 1)")
pmf = binomial(64, 0.5, range(0, 65))
mu, var = mean_var(range(65), pmf)
centers, w, dens = standardized_bars(pmf, mu, sqrt(var))
err = max(abs(d - g) for d, g in zip(dens, normal_pdf(0, 1, centers)))
mass = sum(d * w for d in dens)
print(f"  sup-err = {err:.5f}")
print(f"  sum of bar masses = {mass:.6f}")
check("binomial sup-err <= 0.01", err <= 0.01)
check("bar masses sum to 1", abs(mass - 1) < 1e-4)

# 5. max of exponentials -> gumbel ------------------------------------------
print("5. max_pdf of n exp(1) draws at x + ln n vs gumbel_pdf(0, 1)")
zs = [-3 + 0.01 * i for i in range(1101)]        # z in [-3, 8]
gum = gumbel_pdf(0, 1, zs)
for n in (32, 512):
    xs = [z + log(n) for z in zs]
    mp = max_pdf(exponential_cdf(1, xs), exponential_pdf(1, xs), n)
    err = max(abs(a - b) for a, b in zip(mp, gum))
    print(f"  n = {n:4d}: sup-err = {err:.6f}")
    if n == 512:
        check("n=512 sup-err < 0.005", err < 0.005)

# 6. random_walk_pmf vs binomial reindex ------------------------------------
print("6. random_walk_pmf(16)")
positions = range(-16, 17)
walk = random_walk_pmf(16, positions)
total = sum(walk)
binom = binomial(16, 0.5, range(0, 17))
err = max(abs(walk[16 + s] - binom[(16 + s) // 2])
          for s in range(-16, 17, 2))
print(f"  sum = {total:.6f}")
print(f"  max |P(S_16 = s) - binom(16, (16+s)/2)| = {err:.2e}")
check("random_walk_pmf sums to 1", abs(total - 1) < 1e-9)
check("matches binomial reindex", err < 1e-12)

# 7. walk_path reproducibility ----------------------------------------------
print("7. walk_path(1024, seed=7) nested subsampling")
a = walk_path(1024, seed=7)[::64]
b = walk_path(1024, seed=7)[::64]
print(f"  same seed twice, subsampled [::64], equal: {a == b}")
print(f"  subsample has {len(a)} points (expect 17)")
check("reproducible", a == b)
check("17 points", len(a) == 17)

# 8. walker_positions evolve, not resimulate --------------------------------
print("8. walker_positions(300, [16, 64, 256], seed=3)")
recs = walker_positions(300, [16, 64, 256], seed=3)
p16, p64, _ = recs
print(f"  records = {len(recs)}, walkers each = "
      f"{[len(r) for r in recs]}")
moved = sum(1 for x, y in zip(p16, p64) if x != y)
max_jump = max(abs(y - x) for x, y in zip(p16, p64))
par_ok = all((y - x) % 2 == 0 for x, y in zip(p16, p64))
print(f"  walkers that moved between step 16 and 64: {moved}/300")
print(f"  max |pos_64 - pos_16| = {max_jump} (must be <= 48), "
      f"parity consistent: {par_ok}")
check("3 records of 300", len(recs) == 3 and all(len(r) == 300 for r in recs))
check("positions evolved", moved > 0)
check("continuity |diff| <= 48 and even", max_jump <= 48 and par_ok)

# 9. poisson_times + grid_events --------------------------------------------
print("9. poisson_times(3, 1.0, seed=11)")
times = poisson_times(3, 1.0, seed=11)
print(f"  times = {[round(t, 4) for t in times]}")
for n_cells in (12, 240):
    cells = grid_events(times, n_cells, 1.0)
    covered = all(min(int(t / 1.0 * n_cells), n_cells - 1) in cells
                  for t in times)
    print(f"  n_cells = {n_cells:3d}: {len(cells)} event cells "
          f"(<= {len(times)} arrivals), every time in a reported cell: "
          f"{covered}")
    check(f"grid_events n_cells={n_cells}",
          len(cells) <= len(times) and covered)

# 10. ContinuousChart Transform invariant ------------------------------------
print("10. ContinuousChart Transform invariant (imports manim, may be slow)")
from lib.charts import ContinuousChart  # noqa: E402  (manim import is heavy)

chart = ContinuousChart(-4, 4, 0.5)
m = 17
centers = [-4 + 0.5 * i for i in range(m)]
a = chart.bars_at(centers, 0.45, [0.1] * m)
b = chart.bars_at(centers, 0.30, [0.3 + 0.01 * i for i in range(m)])
print(f"  bars_at: len(a) = {len(a)}, len(b) = {len(b)}, m = {m}")
check("bars_at counts match", len(a) == len(b) == m)
h1 = chart.hist_bars([0.1] * 40)
h2 = chart.hist_bars([0.2 + 0.005 * i for i in range(40)])
print(f"  hist_bars: len(h1) = {len(h1)}, len(h2) = {len(h2)}")
check("hist_bars counts match", len(h1) == len(h2) == 40)

# 11. ecdf / bin_density sanity ----------------------------------------------
print("11. ecdf and bin_density sanity")
grid = [0.0, 0.25, 0.49, 0.5, 0.51, 1.0]
e = ecdf([0.5], grid)
print(f"  ecdf([0.5]) on {grid} = {e}")
check("ecdf steps at 0.5", e == [0.0, 0.0, 0.0, 1.0, 1.0, 1.0])

import numpy as np  # noqa: E402

rng = np.random.default_rng(0)
sample = [float(x) for x in rng.normal(0, 1, 20000)]
edges = [-6 + 0.25 * i for i in range(49)]
dens = bin_density(sample, edges)
integral = sum(d * 0.25 for d in dens)
print(f"  normal sample: integral of bin_density = {integral:.6f}")
check("sample density integrates to ~1", abs(integral - 1) < 0.01)

probs = binomial(10, 0.5, range(0, 11))
edges = [k - 0.5 for k in range(0, 12)]
dens = bin_density(list(range(0, 11)), edges, weights=probs)
integral = sum(d * 1.0 for d in dens)
print(f"  exact binomial weights: integral = {integral:.6f}")
check("exact-weight density integrates to 1", abs(integral - 1) < 1e-9)

# ---------------------------------------------------------------------------
print()
if FAILED:
    print(f"FAILED: {len(FAILED)} check(s): {FAILED}")
    sys.exit(1)
print("all checks passed")
