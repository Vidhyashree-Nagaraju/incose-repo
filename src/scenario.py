import numpy as np
import pandas as pd

HORIZON = 320.0
A_TRUE = 130
B_TRUE = 0.030
K_SEVERITY = 0.9
K_COMPLEXITY = 0.6
RECURRENCE_RATE = 0.08

CONTEXT_WINDOWS = [
    {"id": 1, "start": 30, "end": 70, "severity": 2, "complexity": 1,
     "label": "Navigation subsystem integration"},
    {"id": 2, "start": 110, "end": 140, "severity": 1, "complexity": 1,
     "label": "System-level stress testing"},
    {"id": 3, "start": 160, "end": 175, "severity": 2, "complexity": 0,
     "label": "Configuration-change regression"},
    {"id": 4, "start": 205, "end": 235, "severity": 1, "complexity": 0,
     "label": "Acceptance testing"},
    {"id": 5, "start": 250, "end": 300, "severity": 2, "complexity": 1,
     "label": "Final integration (late build)"},
]

SUBSYSTEMS = ["Navigation", "Control", "Communications", "Power", "Thermal"]
SUBSYSTEM_WEIGHTS = [0.25, 0.20, 0.25, 0.15, 0.15]

TEST_PHASES = [("Unit", 0, 80), ("Integration", 80, 160),
               ("System", 160, 260), ("Acceptance", 260, 320)]

FIX_COMPLEXITY_BETA = {0: (2, 5), 1: (3, 3), 2: (5, 2)}

SEVERITY_LABELS = {0: "Minor", 1: "Major", 2: "Critical"}


def active_window(t):
    for w in CONTEXT_WINDOWS:
        if w["start"] <= t <= w["end"]:
            return w
    return None


def severity_at(t):
    w = active_window(t)
    return (w["severity"], w["complexity"], w["id"]) if w else (0, 0, 0)


def test_phase_at(t):
    for i, (name, start, end) in enumerate(TEST_PHASES, 1):
        if start <= t < end or (i == len(TEST_PHASES) and t <= end):
            return name, i
    return TEST_PHASES[-1][0], len(TEST_PHASES)


def fault_class_for_phase(phase, rng):
    if phase == "Unit":
        return rng.choice(["Logic", "Configuration"], p=[0.7, 0.3])
    if phase == "Integration":
        return rng.choice(["Interface", "Logic", "Configuration"], p=[0.6, 0.25, 0.15])
    if phase == "System":
        return rng.choice(["Timing", "Resource", "Interface"], p=[0.45, 0.35, 0.20])
    return rng.choice(["Configuration", "Logic", "Timing"], p=[0.4, 0.35, 0.25])


def near_window_boundary(t, margin=5.0):
    for w in CONTEXT_WINDOWS:
        if abs(t - w["start"]) <= margin or abs(t - w["end"]) <= margin:
            return 1
    return 0


def simulate_discovery_times(rng, a=A_TRUE, b=B_TRUE, horizon=HORIZON):
    times = []
    t = 0.0
    lam_max = a * b
    while t < horizon:
        t += rng.exponential(1.0 / lam_max)
        if t >= horizon:
            break
        s, c, _ = severity_at(t)
        b_eff = b * np.exp(-K_SEVERITY * s - K_COMPLEXITY * c)
        lam_t = a * b_eff * np.exp(-b_eff * t)
        if rng.uniform() < lam_t / lam_max:
            times.append(t)
    return np.array(times)


def generate(seed=7):
    rng = np.random.default_rng(seed)
    times = simulate_discovery_times(rng)
    rows = []
    for i, t in enumerate(times, 1):
        s, c, window_id = severity_at(t)
        phase, phase_id = test_phase_at(t)
        subsystem = rng.choice(SUBSYSTEMS, p=SUBSYSTEM_WEIGHTS)
        fault = fault_class_for_phase(phase, rng)
        recurrence = int(rng.uniform() < RECURRENCE_RATE and i > 5)
        recurrence_ref = rng.integers(1, i) if recurrence else None
        alpha, beta = FIX_COMPLEXITY_BETA[s]
        rows.append({
            "defect_id": i,
            "discovery_time": round(t, 2),
            "severity": s,
            "severity_label": SEVERITY_LABELS[s],
            "subsystem": subsystem,
            "fault_class": fault,
            "recurrence": recurrence,
            "recurrence_ref": recurrence_ref,
            "fix_complexity": round(rng.beta(alpha, beta), 3),
            "test_phase": phase,
            "test_phase_id": phase_id,
            "integration_marker": near_window_boundary(t),
            "window_id": window_id,
            "complexity": c,
            "confidence": 1.0,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate()
    print(f"Generated {len(df)} defect records over {HORIZON:.0f} hours")
    print(df["severity_label"].value_counts().to_string())
