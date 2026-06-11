from common import HORIZON, load_case_study
from src.srgm import fit_goel_okumoto, go_mean_value, laplace_trend


def main():
    df = load_case_study()
    times = df["discovery_time"].values
    a_hat, b_hat = fit_goel_okumoto(times, HORIZON)

    print(f"Defects observed: {len(times)} over {HORIZON:.0f} hours")
    print(f"Goel-Okumoto MLE: a = {a_hat:.1f}, b = {b_hat:.4f}")
    print(f"Estimated remaining defects: {a_hat - len(times):.1f}")
    print(f"Predicted m({HORIZON:.0f}) = {go_mean_value(HORIZON, a_hat, b_hat):.1f}")
    print(f"Laplace trend factor: {laplace_trend(times, HORIZON):.2f}")


if __name__ == "__main__":
    main()
