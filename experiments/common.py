import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

DATA_CSV = os.path.join(os.path.dirname(__file__), "..", "data",
                        "aerospace_defects_case_study.csv")
HORIZON = 320.0


def load_case_study():
    return pd.read_csv(DATA_CSV)
