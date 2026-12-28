"""Verify the saved model, prediction tool and validation checks."""

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd
from prediction_tool import MODEL_PATH, load_model, predict_loan_risk

ROOT = Path(__file__).resolve().parent
# Independent feature order taken from Member 3's training script.
EXPECTED_FEATURES = [
    "age", "income", "loan_amount", "credit_score",
    "employment_years", "num_dependants", "debt_ratio",
]
CASES = [
    {"age": 35, "income": 300000, "loan_amount": 1800000,
     "credit_score": 650, "employment_years": 7, "num_dependants": 2},
    {"age": 29, "income": 100000, "loan_amount": 4500000,
     "credit_score": 320, "employment_years": 2, "num_dependants": 4},
]


def direct_prediction(model, case):
    """Independently prepare the row and call the saved classifier."""
    ratio = round(case["loan_amount"] / (12 * case["income"]), 3)
    row = pd.DataFrame([{**case, "debt_ratio": ratio}], columns=EXPECTED_FEATURES)
    return int(model.predict(row)[0]), ratio


def verify_invalid_inputs():
    """Check fractional, string, and boolean values in every integer field."""
    fields = ("age", "credit_score", "employment_years", "num_dependants")
    tests = [(field, value) for field in fields for value in (1.5, "7", True)]
    tests += [("income", 0), ("loan_amount", -1), ("age", 0),
              ("credit_score", 851), ("employment_years", 36),
              ("num_dependants", -1)]
    for field, value in tests:
        case = {**CASES[0], field: value}
        # Check both the LangChain interface and direct Python function.
        for call in (lambda: predict_loan_risk.invoke(case),
                     lambda: predict_loan_risk.func(**case)):
            try:
                call()
            except ValueError:
                continue
            raise AssertionError(f"Invalid {field}={value!r} was accepted")
    print(f"PASS: {len(tests)} invalid-input cases rejected by both interfaces")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true", help="Run the team's trainer first.")
    args = parser.parse_args()

    if args.train:
        previous = MODEL_PATH.stat().st_mtime_ns if MODEL_PATH.exists() else None
        subprocess.run([sys.executable, str(ROOT / "train.py")], cwd=ROOT, check=True)
        assert MODEL_PATH.is_file(), "Training did not generate model.pkl at the tool path"
        assert previous is None or MODEL_PATH.stat().st_mtime_ns != previous, "Model was not refreshed"

    print(f"Expected model path: {MODEL_PATH}")
    model = load_model()
    assert list(model.feature_names_in_) == EXPECTED_FEATURES
    print("PASS: saved model loads with the expected seven feature names")

    for number, case in enumerate(CASES, start=1):
        expected_class, expected_ratio = direct_prediction(model, case)
        result = predict_loan_risk.invoke(case)
        assert result["predicted_class"] == expected_class
        assert result["debt_ratio"] == expected_ratio
        print(f"PASS: Case {number}: ratio={expected_ratio}, model={expected_class}, tool={result['predicted_class']}")

    verify_invalid_inputs()


if __name__ == "__main__":
    main()
