import streamlit as st

from agent import ask              # search, model and chat agent
from main import FIELDS, check     # same checks as the terminal menu

st.set_page_config(page_title="Loan Assistant", page_icon="🏦")

LABELS = {"age": "Age", "income": "Monthly income (₦)",
          "loan_amount": "Loan amount (₦)", "credit_score": "Credit score (300–850)",
          "employment_years": "Years employed", "num_dependants": "Dependants"}
EXAMPLE = {"age": 35, "income": 300000, "loan_amount": 1800000,
           "credit_score": 650, "employment_years": 7, "num_dependants": 2}

st.session_state.setdefault("case", None)
st.session_state.setdefault("chat", [])
for name, _, _ in FIELDS:
    st.session_state.setdefault(name, None)


def use_example():
    for name, _, number_type in FIELDS:
        st.session_state[name] = number_type(EXAMPLE[name])


def clear_case():
    st.session_state.case = None
    for name, _, _ in FIELDS:
        st.session_state[name] = None


# ---------- Side panel: the loan case ----------
with st.sidebar:
    st.header("📝 Loan case")
    st.caption("Use invented numbers only.")
    st.button("✨ Fill an example", on_click=use_example, width="stretch")
    for name, _, number_type in FIELDS:
        st.number_input(LABELS[name], value=None, step=number_type(1), key=name)

    if st.button("💾 Save case", type="primary", width="stretch"):
        entered = {name: st.session_state[name] for name, _, _ in FIELDS}
        errors = [f"{LABELS[n]}: please fill this in."
                  for n, v in entered.items() if v is None]
        if not errors:
            for name, value in entered.items():
                problem = check(name, value, entered)
                if problem:
                    errors.append(f"{LABELS[name]}: {problem}")
        if errors:
            for message in errors:
                st.error(message)
        else:
            st.session_state.case = entered

    st.button("🗑️ Clear case", on_click=clear_case, width="stretch")

    if st.session_state.case:
        st.success("Case saved ✅")
    else:
        st.info("No case saved yet.")

# ---------- Main area: the chat ----------
st.title("🏦 Loan Assistant")
st.caption("A classroom exercise. It does not make lending decisions.")

question = None
first, second, third = st.columns(3)
if first.button("What is class 1?", width="stretch"):
    question = "What does class 1 mean?"
if second.button("Pay off early?", width="stretch"):
    question = "Can I pay off a Salary Advance early?"
if third.button("🔍 Predict my case", type="primary", width="stretch"):
    question = "Run the model on my case."

typed = st.chat_input("Ask a question about the loan documents or your case")
question = typed or question

if not st.session_state.chat and not question:
    st.write("👋 Hello! Tap a button above or type a question below.")

for old_question, old_answer, old_tools in st.session_state.chat:
    st.chat_message("user").write(old_question)
    with st.chat_message("assistant"):
        st.write(old_answer)
        st.caption(f"🛠️ Tools used: {old_tools}")

if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, tools_used = ask(question, st.session_state.case)
        tools_text = ", ".join(tools_used) or "none"
        st.write(answer)
        st.caption(f"🛠️ Tools used: {tools_text}")
    st.session_state.chat.append((question, answer, tools_text))