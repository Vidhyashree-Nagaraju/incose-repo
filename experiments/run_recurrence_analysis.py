from common import load_case_study
from src.analysis import recurrence_summary, trend_by_phase


def main():
    df = load_case_study()
    rec = recurrence_summary(df)
    print(f"Recurrent defects: {rec['total']} ({rec['rate']:.1%} of all discoveries)")
    print(f"By phase: {rec['by_phase']}")
    print(f"By severity: {rec['by_severity']}")
    print()
    print(f"{'Phase':<13} {'n':>4} {'Laplace':>9}")
    print("-" * 28)
    for phase, r in trend_by_phase(df).items():
        print(f"{phase:<13} {r['count']:>4} {r['laplace']:>9.2f}")


if __name__ == "__main__":
    main()
