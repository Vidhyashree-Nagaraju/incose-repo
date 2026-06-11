from common import HORIZON, load_case_study
from src.analysis import severity_stratified_fit


def main():
    df = load_case_study()
    results = severity_stratified_fit(df, HORIZON)

    print(f"{'Severity':<10} {'n':>4} {'a_hat':>8} {'b_hat':>9} {'remaining':>10}")
    print("-" * 45)
    for label in ["Minor", "Major", "Critical"]:
        if label not in results:
            continue
        r = results[label]
        print(f"{label:<10} {r['count']:>4} {r['a_hat']:>8.1f} "
              f"{r['b_hat']:>9.4f} {r['remaining']:>10.1f}")


if __name__ == "__main__":
    main()
