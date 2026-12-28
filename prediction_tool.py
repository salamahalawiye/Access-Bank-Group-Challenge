"""Member 4: educational loan-risk prediction tool."""

import math
import pickle
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool
from pydantic import StrictInt

MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"
INPUT_FIELDS = [
    "age", "income", "loan_amount", "credit_score",
    "employment_years", "num_dependants"
]
FEATURES = INPUT_FIELDS + ["debt_ratio"]


def load_model():
    """Load the trusted model generated locally by train.py."""
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model missing at {MODEL_PATH}. Run train.py from the repository root.")
    with MODEL_PATH.open("rb") as file:
        model = pickle.load(file)
    if list(model.feature_names_in_) != FEATURES:
        raise ValueError("Saved model features do not match the required order.")
    return model


@tool
def predict_loan_risk(
    age: StrictInt,
    income: float,
    loan_amount: float,
    credit_score: StrictInt,
    employment_years: StrictInt,
    num_dependants: StrictInt,
) -> dict:
    """Predict loan risk for a fictional case. All ages, scores and counts must be integers."""

    # StrictInt prevents silent conversion by the tool's input schema.
    # Explicit checks also protect direct calls to the underlying function.
    for name, value in {
        "age": age,
        "credit_score": credit_score,
        "employment_years": employment_years,
        "num_dependants": num_dependants,
    }.items():
        if type(value) is not int:
            raise ValueError(f"{name} must be a whole number (integer).")

    if not all(math.isfinite(x) and x > 0 for x in (income, loan_amount)):
        raise ValueError("Income and loan amount must be finite and positive.")
    if age <= 0:
        raise ValueError("Age must be positive.")
    if not 300 <= credit_score <= 850:
        raise ValueError("Credit score must be between 300 and 850.")
    if not 0 <= employment_years <= age:
        raise ValueError("Employment years must be between zero and age.")
    if num_dependants < 0:
        raise ValueError("Number of dependants cannot be negative.")

    debt_ratio = round(loan_amount / (12 * income), 3)
    if not math.isfinite(debt_ratio):
        raise ValueError("Debt ratio must be finite.")

    features = pd.DataFrame([{
        "age": age,
        "income": income,
        "loan_amount": loan_amount,
        "credit_score": credit_score,
        "employment_years": employment_years,
        "num_dependants": num_dependants,
        "debt_ratio": debt_ratio,
    }], columns=FEATURES)

    prediction = int(load_model().predict(features)[0])
    if prediction not in (0, 1):
        raise ValueError("Unexpected class returned by the model.")

    return {
        "tool": "predict_loan_risk",
        "debt_ratio": debt_ratio,
        "predicted_class": prediction,
        "risk_level": "Higher risk" if prediction == 1 else "Lower risk",
        "disclaimer": "Educational prediction only, not a lending decision.",
    }
