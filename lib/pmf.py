"""Discrete probability mass functions, in log-gamma form.

Every function returns a list of probabilities aligned to `ks`. Impossible
outcomes come back as exactly 0.0 rather than raising — e.g. a hypergeometric
population with only 6 successes gives P(k = 7) = 0 for free, which is what
makes the small-N truncation show up correctly in the bars.
"""

from bisect import bisect_right
from math import erf, exp, lgamma, log


def _log_comb(a, b):
    """log C(a, b), generalized to real a via lgamma. -inf when impossible."""
    if b < -1e-9 or a - b < -1e-9:
        return float("-inf")
    return lgamma(a + 1) - lgamma(b + 1) - lgamma(a - b + 1)


def _exp_or_zero(v):
    return 0.0 if v == float("-inf") else exp(v)


def hypergeometric(N, K, n, ks):
    """Draw n from a population of N containing K successes, WITHOUT
    replacement. P(k) = C(K,k)·C(N-K,n-k) / C(N,n)."""
    return [
        _exp_or_zero(_log_comb(K, k) + _log_comb(N - K, n - k)
                     - _log_comb(N, n))
        for k in ks
    ]


def binomial(n, p, ks):
    """n independent trials, each a success with probability p.
    P(k) = C(n,k)·p^k·(1-p)^(n-k)."""
    return [
        _exp_or_zero(_log_comb(n, k) + k * log(p) + (n - k) * log(1 - p))
        for k in ks
    ]


def poisson(lam, ks):
    """Rare events at rate lam. P(k) = e^-lam · lam^k / k!."""
    return [exp(-lam + k * log(lam) - lgamma(k + 1)) for k in ks]


def normal_pdf(mu, sigma, xs):
    """Continuous — handy for overlaying a limiting bell curve on bars."""
    from math import pi, sqrt
    return [
        exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * sqrt(2 * pi))
        for x in xs
    ]


def geometric(p, ks):
    """Trial on which the first success lands.
    P(k) = (1-p)^(k-1) · p, supported on k ≥ 1."""
    return [
        0.0 if k < 1 else exp((k - 1) * log(1 - p) + log(p))
        for k in ks
    ]


def negative_binomial(r, p, ks):
    """Trial on which the r-th success lands.
    P(k) = C(k-1, r-1)·p^r·(1-p)^(k-r), supported on k ≥ r."""
    return [
        0.0 if k < r else
        _exp_or_zero(_log_comb(k - 1, r - 1) + r * log(p)
                     + (k - r) * log(1 - p))
        for k in ks
    ]


def exponential_pdf(lam, xs):
    """Waiting time at rate lam. f(x) = lam·e^(-lam·x); 0 for x < 0."""
    return [0.0 if x < 0 else lam * exp(-lam * x) for x in xs]


def exponential_cdf(lam, xs):
    """F(x) = 1 - e^(-lam·x); 0 for x < 0."""
    return [0.0 if x < 0 else 1 - exp(-lam * x) for x in xs]


def normal_cdf(mu, sigma, xs):
    """Φ((x - mu)/sigma), via math.erf."""
    from math import sqrt
    return [0.5 * (1 + erf((x - mu) / (sigma * sqrt(2)))) for x in xs]


def gamma_pdf(k, theta, xs):
    """Gamma with shape k and scale theta — k ≥ 1 only (the density
    diverges at 0 for k < 1). f(x) = x^(k-1)·e^(-x/θ) / (Γ(k)·θ^k);
    0 at x ≤ 0."""
    return [
        0.0 if x <= 0 else
        exp((k - 1) * log(x) - x / theta - lgamma(k) - k * log(theta))
        for x in xs
    ]


def gumbel_pdf(mu, beta, xs):
    """The max-of-many limit. f(x) = (1/β)·e^(-(z + e^(-z))),
    z = (x - mu)/β."""
    return [
        exp(-((x - mu) / beta + exp(-(x - mu) / beta))) / beta
        for x in xs
    ]


def convolve(pa, pb):
    """Distribution of a sum: plain O(n·m) discrete convolution. The lists
    carry no offsets, so result index i is the outcome
    (start of pa's support) + (start of pb's support) + i."""
    out = [0.0] * (len(pa) + len(pb) - 1)
    for i, a in enumerate(pa):
        for j, b in enumerate(pb):
            out[i + j] += a * b
    return out


def self_convolve(pmf, n):
    """The sum of n iid copies, by repeated convolve (fine for n ≤ 64)."""
    out = list(pmf)
    for _ in range(n - 1):
        out = convolve(out, pmf)
    return out


def mean_var(ks, probs):
    """Mean and variance of a PMF given as parallel lists: (mu, var)."""
    mu = sum(k * p for k, p in zip(ks, probs))
    var = sum(p * (k - mu) ** 2 for k, p in zip(ks, probs))
    return mu, var


def standardized_bars(pmf, mean, sd, m=17, target_w=0.5):
    """Bars for (X - mean)/sd, grouping g = max(1, round(target_w·sd))
    consecutive lattice points per bar, with a fixed count of m bars centred
    on the mode. `pmf` is indexed from lattice point 0, and mean/sd are in
    those lattice units.

    Fixed real-x z-bins alias against the lattice — bar heights wobble ±0.11
    forever — while grouping whole lattice points gives exact mass per bar
    and monotone convergence. Returns (centers_z, width_z, densities): each
    bar's mass is the sum of its lattice probs, density = mass/(g/sd),
    center_z = (mean lattice index of the group − mean)/sd, and bars past the
    ends of the support have density 0.0. The fixed count m is what lets
    scenes Transform one stage's bars into the next."""
    g = max(1, round(target_w * sd))
    mode = max(range(len(pmf)), key=lambda i: pmf[i])
    first = mode - g // 2 - (m // 2) * g
    centers_z, densities = [], []
    for j in range(m):
        lo = first + j * g
        mass = sum(pmf[i] for i in range(max(lo, 0), min(lo + g, len(pmf))))
        centers_z.append((lo + (g - 1) / 2 - mean) / sd)
        densities.append(mass / (g / sd))
    return centers_z, g / sd, densities


def random_walk_pmf(n, positions):
    """Fair ±1 walk after n steps. P(S_n = s) = C(n, (n+s)/2) / 2^n;
    0.0 when s and n differ in parity or |s| > n."""
    return [
        0.0 if abs(s) > n or (n + s) % 2 else
        _exp_or_zero(_log_comb(n, (n + s) // 2) - n * log(2))
        for s in positions
    ]


def max_cdf(cdf_vals, n):
    """CDF of the max of n iid draws: F(x)^n, elementwise."""
    return [F ** n for F in cdf_vals]


def max_pdf(cdf_vals, pdf_vals, n):
    """PDF of the max of n iid draws: n·F(x)^(n-1)·f(x), elementwise."""
    return [n * F ** (n - 1) * f for F, f in zip(cdf_vals, pdf_vals)]


def bin_density(values, edges, weights=None):
    """Histogram densities, len(edges) - 1 of them: for each bin
    [e_j, e_{j+1}), the total weight of the values inside divided by the bin
    width. Weights default to 1/len(values), so raw samples give an empirical
    density; passing exact probs as weights gives a binned PMF."""
    if weights is None:
        weights = [1 / len(values)] * len(values)
    mass = [0.0] * (len(edges) - 1)
    for v, w in zip(values, weights):
        j = bisect_right(edges, v) - 1
        if 0 <= j < len(mass) and v < edges[j + 1]:
            mass[j] += w
    return [m / (edges[j + 1] - edges[j]) for j, m in enumerate(mass)]


def ecdf(samples, xs):
    """Empirical CDF: for each grid x, the fraction of samples ≤ x."""
    srt = sorted(samples)
    return [bisect_right(srt, x) / len(srt) for x in xs]
