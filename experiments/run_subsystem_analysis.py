from common import load_case_study
from src.analysis import integration_alignment, subsystem_composition


def main():
    df = load_case_study()
    print(subsystem_composition(df).to_string())
    print()
    align = integration_alignment(df)
    print(f"Defects flagged near integration boundaries: {align['marked_defects']} "
          f"({align['share']:.1%} of total)")
    print(f"Critical share among flagged defects: {align['critical_among_marked']:.1%}")


if __name__ == "__main__":
    main()
