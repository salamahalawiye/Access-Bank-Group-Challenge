
import os
import json
from getpass import getpass
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from prediction_tool import predict_loan_risk

api_key = os.getenv("api_key") or getpass("Enter your class API key: ")

llm = ChatOpenAI(
    base_url="https://museglimmer30b.publicaai.com/v1",
    model="meta-models/Muse-Glimmer-30B",
    api_key=api_key,
    temperature=0
)

agent = create_agent(
    model=llm,
    tools=[predict_loan_risk],
    system_prompt="""
    You are an educational loan risk assistant.
    Always call predict_loan_risk for predictions.
    Use the exact six values supplied.
    Explain the actual predicted class.
    State that the result is not a lending decision.
    """
)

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
    print(f"\nTesting Case {number}")

    response = agent.invoke({
        "messages": [{
            "role": "user",
            "content": "Predict risk for this fictional case: "
                       + json.dumps(case)
        }]
    })

    for message in response["messages"]:
        message.pretty_print()
