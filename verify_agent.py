"""Live checks of the LLM's actual tool call, tool result and final answer."""

import json
import os
import re
from getpass import getpass

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from prediction_tool import load_model, predict_loan_risk
from verify_predictions import CASES, direct_prediction


def verify_response(messages, case, expected_class, expected_ratio):
    """Fail unless the message trace proves the real prediction call."""
    calls = [call for message in messages for call in getattr(message, "tool_calls", [])]
    assert len(calls) == 1, f"Expected one tool call; received {len(calls)}"
    call = calls[0]
    assert call["name"] == "predict_loan_risk", "Wrong tool selected"
    assert call["args"] == case, f"Tool arguments differ: {call['args']}"
    for field in ("age", "credit_score", "employment_years", "num_dependants"):
        assert type(call["args"][field]) is int, f"{field} was not an integer"

    tool_messages = [
        message for message in messages
        if getattr(message, "type", "") == "tool"
        and getattr(message, "tool_call_id", None) == call["id"]
    ]
    assert len(tool_messages) == 1, "Matching tool response not found"
    payload = json.loads(tool_messages[0].content)
    assert payload["tool"] == "predict_loan_risk"
    assert payload["predicted_class"] == expected_class, "Tool class differs from model"
    assert payload["debt_ratio"] == expected_ratio, "Debt ratio differs"

    final = messages[-1]
    assert final.type == "ai" and not final.tool_calls, "No final agent response"
    answer = final.content
    assert isinstance(answer, str), "Expected a textual answer"
    labels = re.findall(r"(?im)^\s*Predicted class:\s*([01])\s*$", answer.replace("*", ""))
    assert labels == [str(expected_class)], f"Final answer does not report the actual class: {answer}"
    assert "not a lending decision" in answer.lower(), "Missing educational disclaimer"
    return call["args"], payload, answer


def main():
    key = os.getenv("api_key") or getpass("Enter your class API key: ")
    llm = ChatOpenAI(
        base_url=os.getenv("base_url", "https://museglimmer30b.publicaai.com/v1"),
        model=os.getenv("chat_model_name", "meta-models/Muse-Glimmer-30B"),
        api_key=key,
        temperature=0,
        timeout=60,
        max_retries=1,
    )
    agent = create_agent(
        model=llm,
        tools=[predict_loan_risk],
        system_prompt=(
            "You are an educational loan-risk assistant. Call predict_loan_risk "
            "exactly once using the six supplied values without changing them. "
            "After receiving the result, start your answer with one plain-text line "
            "in the format Predicted class: 0 or Predicted class: 1, using the actual "
            "returned class. Then explain the returned risk level and debt ratio. "
            "Include the sentence: This is not a lending decision."
        ),
    )
    model = load_model()
    for number, case in enumerate(CASES, start=1):
        expected_class, expected_ratio = direct_prediction(model, case)
        response = agent.invoke({"messages": [{
            "role": "user",
            "content": "Predict risk for this fictional case: " + json.dumps(case),
        }]}, config={"recursion_limit": 8})
        args, payload, answer = verify_response(response["messages"], case, expected_class, expected_ratio)
        print(f"\nPASS: Case {number}")
        print("Actual tool arguments:", args)
        print("Tool result:", payload)
        print("Saved model class:", expected_class)
        print("Final agent answer:", answer)
    print("\nPASS: both live agent verification cases")


if __name__ == "__main__":
    main()
