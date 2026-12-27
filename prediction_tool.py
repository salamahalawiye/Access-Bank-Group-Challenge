
import pickle
import math
import pandas as pd
from pathlib import Path
from langchain_core.tools import tool


@tool
def predict_loan_risk(
    age: int,
    income: float,
    loan_amount: float,
    credit_score: int,
    employment_years: int,
    num_dependants: int
) -> dict:
    """Predict loan risk for a fictional case."""

    if not all(math.isfinite(x) for x in [income, loan_amount]):
        raise ValueError("Amounts must be finite numbers.")

    if age <= 0 or income <= 0 or loan_amount <= 0:
        raise ValueError("Age and amounts must be positive.")

    if not 300 <= credit_score <= 850:
        raise ValueError("Invalid credit score.")

    if not 0 <= employment_years <= age:
        raise ValueError("Invalid employment years.")

    if num_dependants < 0:
        raise ValueError("Invalid number of dependants.")

    debt_ratio = round(loan_amount / (12 * income), 3)

    features = pd.DataFrame([{
        "age": age,
        "income": income,
        "loan_amount": loan_amount,
        "credit_score": credit_score,
        "employment_years": employment_years,
        "num_dependants": num_dependants,
        "debt_ratio": debt_ratio
    }])

    model_path = Path(__file__).resolve().parent / "model.pkl"

    with open(model_path, "rb") as file:
        model = pickle.load(file)

    prediction = int(model.predict(features)[0])

    return {
        "tool": "predict_loan_risk",
        "debt_ratio": debt_ratio,
        "predicted_class": prediction,
        "risk_level": "Higher risk" if prediction == 1 else "Lower risk",
        "disclaimer": "Educational prediction only, not a lending decision."
    }
