
import pickle
import pandas as pd
from prediction_tool import predict_loan_risk

with open("model.pkl", "rb") as file:
    model = pickle.load(file)

cases = [
    {
        "age": 35,
        "income": 300000,
        "loan_amount": 1800000,
        "credit_score": 650,
        "employment_years": 7,
        "num_dependants": 2
    },
    {
        "age": 29,
        "income": 100000,
        "loan_amount": 4500000,
        "credit_score": 320,
        "employment_years": 2,
        "num_dependants": 4
    }
]

for number, case in enumerate(cases, start=1):

    debt_ratio = round(
        case["loan_amount"] / (12 * case["income"]), 3
    )

    features = pd.DataFrame([{
        **case,
        "debt_ratio": debt_ratio
    }])

    direct_prediction = int(model.predict(features)[0])

    tool_result = predict_loan_risk.invoke(case)
    tool_prediction = tool_result["predicted_class"]

    print(f"\nCase {number}")
    print("Input values:", case)
    print("Debt ratio:", debt_ratio)
    print("Direct model prediction:", direct_prediction)
    print("Tool prediction:", tool_prediction)
    print("Predictions match:", direct_prediction == tool_prediction)

    assert direct_prediction == tool_prediction
