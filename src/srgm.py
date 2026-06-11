import numpy as np
from scipy.optimize import minimize_scalar


def go_mean_value(t, a, b):
    return a * (1.0 - np.exp(-b * t))


def go_intensity(t, a, b):
    return a * b * np.exp(-b * t)


def fit_goel_okumoto(times, horizon=None):
    times = np.sort(np.asarray(times, dtype=float))
    n = len(times)
    T = horizon if horizon is not None else times[-1]

    def neg_log_likelihood(b):
        if b <= 0:
            return np.inf
        a = n / (1.0 - np.exp(-b * T))
        ll = n * np.log(a * b) - b * times.sum() - a * (1.0 - np.exp(-b * T))
        return -ll

    result = minimize_scalar(neg_log_likelihood, bounds=(1e-6, 1.0), method="bounded")
    b_hat = result.x
    a_hat = n / (1.0 - np.exp(-b_hat * T))
    return a_hat, b_hat


def laplace_trend(times, horizon=None):
    times = np.sort(np.asarray(times, dtype=float))
    n = len(times)
    T = horizon if horizon is not None else times[-1]
    return (times.sum() / n - T / 2.0) / (T * np.sqrt(1.0 / (12.0 * n)))


def empirical_mvf(times, grid):
    times = np.sort(np.asarray(times, dtype=float))
    return np.searchsorted(times, grid, side="right")


def remaining_defects(a_hat, n_observed):
    return max(a_hat - n_observed, 0.0)
