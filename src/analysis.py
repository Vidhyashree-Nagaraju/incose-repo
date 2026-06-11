import numpy as np
import pandas as pd

from .srgm import fit_goel_okumoto, go_mean_value, laplace_trend


def severity_stratified_fit(df, horizon=320.0):
    results = {}
    for label, group in df.groupby("severity_label"):
        times = group["discovery_time"].values
        if len(times) < 5:
            continue
        a_hat, b_hat = fit_goel_okumoto(times, horizon)
        results[label] = {
            "count": len(times),
            "a_hat": a_hat,
            "b_hat": b_hat,
            "remaining": a_hat - len(times),
        }
    return results


def subsystem_composition(df):
    table = pd.crosstab(df["subsystem"], df["severity_label"])
    table["Total"] = table.sum(axis=1)
    critical_col = table.get("Critical", pd.Series(0, index=table.index))
    table["Critical %"] = (100 * critical_col / table["Total"]).round(1)
    return table.sort_values("Critical %", ascending=False)


def recurrence_summary(df):
    rec = df[df["recurrence"] == 1]
    by_phase = rec.groupby("test_phase").size()
    by_severity = rec.groupby("severity_label").size()
    return {
        "total": len(rec),
        "rate": len(rec) / len(df),
        "by_phase": by_phase.to_dict(),
        "by_severity": by_severity.to_dict(),
    }


def windowed_rates(df, horizon=320.0, width=10.0):
    edges = np.arange(0, horizon + width, width)
    centers = (edges[:-1] + edges[1:]) / 2
    rates = {}
    for label, group in df.groupby("severity_label"):
        counts, _ = np.histogram(group["discovery_time"], bins=edges)
        rates[label] = counts / width
    return centers, rates


def trend_by_phase(df, horizon=320.0):
    results = {}
    for phase, group in df.groupby("test_phase"):
        times = group["discovery_time"].values
        if len(times) < 5:
            continue
        results[phase] = {
            "count": len(times),
            "laplace": laplace_trend(times - times.min(), times.max() - times.min()),
        }
    return results


def integration_alignment(df, margin=5.0):
    marked = df[df["integration_marker"] == 1]
    return {
        "marked_defects": len(marked),
        "share": len(marked) / len(df),
        "critical_among_marked": (marked["severity"] == 2).mean() if len(marked) else 0.0,
    }
