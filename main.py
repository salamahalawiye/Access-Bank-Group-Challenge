"""Terminal menu that joins the model, document search and agent."""

import math

from agent import ask  # loads the documents, model tool and chat agent

# name, question shown, type of number
FIELDS = [
    ("age", "Age (whole number): ", int),
    ("income", "Monthly income: ", float),
    ("loan_amount", "Loan amount: ", float),
    ("credit_score", "Credit score (300 to 850): ", int),
    ("employment_years", "Years employed (whole number): ", int),
    ("num_dependants", "Number of dependants: ", int),
]


def check(name, value, case):
    """Return an error message, or None if the value is fine."""
    if not math.isfinite(value):
        return "Enter a normal number."
    if name in ("age", "income", "loan_amount") and value <= 0:
        return "It must be more than zero."
    if name == "credit_score" and not 300 <= value <= 850:
        return "It must be from 300 to 850."
    if name == "employment_years" and not 0 <= value <= case["age"]:
        return "It must be from 0 up to the age."
    if name == "num_dependants" and value < 0:
        return "It cannot be negative."
    return None


def enter_case():
    """Ask for the six values, repeating any that are wrong."""
    print("Use invented numbers only. Type 'back' to cancel.")
    case = {}
    for name, prompt, number_type in FIELDS:
        while True:
            text = input(prompt).strip()
            if text.lower() == "back":
                return None
            try:
                value = number_type(text)
            except ValueError:
                print("That is not a valid number. Try again.")
                continue
            error = check(name, value, case)
            if error:
                print(error)
                continue
            case[name] = value
            break
    return case


def show(question, case):
    answer, tools_used = ask(question, case)
    print("\nTOOLS USED:", ", ".join(tools_used) or "none")
    print("ANSWER:", answer)


def main():
    current_case = None
    while True:
        print("\n1. Ask a question")
        print("2. Enter or replace a case")
        print("3. Predict")
        print("4. Clear case")
        print("5. Exit")
        choice = input("Choose 1-5: ").strip()

        if choice == "1":
            question = input("Your question: ").strip()
            if question:
                show(question, current_case)
            else:
                print("Please type a question.")
        elif choice == "2":
            new_case = enter_case()
            if new_case is None:
                print("Cancelled. Your earlier case is unchanged.")
            else:
                current_case = new_case
                print("Case saved.")
        elif choice == "3":
            if current_case is None:
                print("No case yet. Choose 2 to enter one.")
            else:
                show("Run the model on my case.", current_case)
        elif choice == "4":
            current_case = None
            print("Case cleared.")
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Please choose a number from 1 to 5.")


if __name__ == "__main__":
    main()