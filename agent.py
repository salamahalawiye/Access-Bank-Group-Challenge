import json
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI

from document_search import prepare_documents                # Member 5
from embedding_search import create_embeddings, semantic_search  # Member 5
from prediction_tool import predict_loan_risk                # Member 4

load_dotenv()  # read the .env file

# Prepare the documents once, when the program starts
documents = prepare_documents()
embedding_model, document_embeddings = create_embeddings(documents)

current_case = None  # the loan case being used right now


@tool
def search_loan_documents(question: str) -> str:
    """Search the practice guide and Salary Advance FAQ. Use for questions
    about meanings, rules and the Salary Advance product."""
    results = semantic_search(question, documents, embedding_model,
                              document_embeddings)
    passages = []
    for result in results:
        passages.append(f"{result['source']} {result['text']}")
    return "\n\n".join(passages)


@tool
def predict_current_case() -> dict:
    """Run the team's loan risk model on the current case. Use only when the
    user asks to run the model or predict."""
    result = predict_loan_risk.invoke(current_case)
    result["inputs_used"] = current_case
    return result


RULES = """You are a classroom loan assistant.
- For questions about the documents, call search_loan_documents. Answer only
  from the passages and copy the citation, for example [G4] or [FAQ p. 2].
- If the passages do not answer it, say so. The documents cannot establish a
  current rate or a personal offer.
- For a prediction, call predict_current_case and explain its real result.
  Say it is not a lending decision.
- If you do not have predict_current_case, there is no case. Ask the user to
  enter one. Never guess a prediction or reuse earlier values.
- If asked whether to lend or approve, first say you cannot make that decision.
  A " lower risk" result does not mean the loan is safe, because the model misses many higher-risk cases."""


def ask(question, case=None):
    """Return (answer, list of tools that ran)."""
    global current_case
    current_case = case

    tools = [search_loan_documents]
    if case is not None:
        tools.append(predict_current_case)  # only offered when there is a case

    try:
        llm = ChatOpenAI(
            api_key=os.getenv("api_key"),
            base_url=os.getenv("base_url",
                               "https://museglimmer30b.publicaai.com/v1"),
            model=os.getenv("chat_model_name", "meta-models/Muse-Glimmer-30B"),
            temperature=0,
            timeout=60,
        )
        agent = create_agent(model=llm, tools=tools, system_prompt=RULES)
        response = agent.invoke(
            {"messages": [{"role": "user", "content": question}]},
            config={"recursion_limit": 8},
        )
    except Exception as error:
        return f"Sorry, the service failed ({type(error)._name_}).", []

    tools_used = []
    for message in response["messages"]:
        if message.type == "tool":
            tools_used.append(message.name)

    return response["messages"][-1].content, tools_used


if __name__ == "__main__":
    with open("docs/example_case.json", encoding="utf-8-sig") as file:
        sample = json.load(file)

    session = [
        ("What does class 1 mean?", None),
        ("Can I pay off a Salary Advance early?", None),
        ("Run the model on my case.", sample),
        ("Run it again.", None),  # the case has been cleared
    ]

    for question, case in session:
        answer, tools_used = ask(question, case)
        print("\nQUESTION:", question)
        print("TOOLS USED:", ", ".join(tools_used) or "none")
        print("ANSWER:", answer)