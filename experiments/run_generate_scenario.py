import argparse
import os

from common import DATA_CSV
from src.scenario import generate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--output", default=DATA_CSV.replace(".csv", "_regenerated.csv"))
    args = parser.parse_args()

    df = generate(seed=args.seed)
    df.to_csv(args.output, index=False)
    print(f"Wrote {len(df)} defect records to {os.path.basename(args.output)}")
    print(df["severity_label"].value_counts().to_string())


if __name__ == "__main__":
    main()
