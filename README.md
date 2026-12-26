# Access Bank Loan Assistant

**Beginner capstone · Six teammates · Python terminal app**

Build one assistant that answers questions from two local documents and runs your team's classifier on fictional cases. Show which tool actually ran for each answer.

| Source | Use it for | Example citation |
|---|---|---|
| [Practice guide](docs/loan_guide.txt) | Case inputs, debt ratio and class labels | `[G4]` |
| [Salary Advance FAQ](docs/Salary-Advance-FAQs.pdf) from [Access Bank](https://www.accessbankplc.com/access/media/Media-PDF-Attachment/Salary-Advance-FAQs.pdf) | What the supplied PDF says about the product | `[FAQ p. 2]` |

This is an unofficial classroom exercise. Use invented numbers only. Never request personal identifiers, make lending decisions or present results as bank policy. Websites, accounts, databases and deployment are outside scope.

## What to demonstrate

In one terminal session, a user should be able to ask questions before entering a case, enter or replace a case, request a prediction, clear the case and exit. Handle invalid input and service failures without losing the last valid case.

- **Document questions** — Retrieve evidence from both documents and cite the relevant section or page. Explain when a source cannot establish a current rate or personal offer.
- **Predictions** — Use the six values in the current case. Ask for a case if none is available. Show which tool ran and verify the answer against your saved model.
- **Explanations** — Make clear what the predicted class means and why it cannot determine a lending decision.

> **Hint for the prediction tool** — Think of your trained classifier as a tool the agent can call. Give it the current case and let the agent explain the label it returns. How would you prove the label came from your model?

### Try a session

Imagine a student exploring the [sample case](example_case.json). Try these prompts in order, without restarting the assistant.

1. **“What does class 1 mean?”** The assistant should explain higher risk and cite `[G4]`. It can answer before the student enters any numbers.
2. **“Can I pay off a Salary Advance early?”** The assistant should find the answer in the supplied FAQ and cite `[FAQ p. 2]`. Check whether it finds the passage even though the PDF uses the word “liquidate”.
3. **“Run the model on my case.”** Enter the sample first. The assistant should use the saved values and explain the actual result. Either class is possible.
4. **“Run it again.”** Clear the case first. The assistant should ask for a new case and leave the prediction tool unused.

## Divide the work

Create one GitHub issue and one reviewed pull request per member. Agree on how your parts will work together before you start. The last column shows who reviews each contribution.

| Member | Responsibility | Reviewer |
|---|---|---|
| 1 | Build the terminal, manage the current case, coordinate integration and collect tested dependencies. | 2 |
| 2 | Investigate data quality, validate fictional inputs, prepare consistent features and reproduce the clean setup. | 3 |
| 3 | Train and save the classifier, compare it with a baseline and explain its mistakes. | 4 |
| 4 | Connect the classifier to the agent and verify predictions on two fictional cases. | 5 |
| 5 | Make both documents searchable and check that citations support the answers. | 6 |
| 6 | Help the agent choose the right tool, handle missing information and report actual tool use. | 1 |

Members 5 and 6 share responsibility for the Week 10 embedding and chat setup. Each reviewer runs the contributor's check before approving.

### First team checkpoint

Work in pairs before the full rehearsal. Bring one result from each pair to your next team meeting.

- **Members 1 and 2** — Save the sample, then try replacing it with a case that has zero income. Show which case remains active.
- **Members 3 and 4** — Compare the saved model's output with the tool's output for the same six inputs. Check the values and their order as well as the label.
- **Members 5 and 6** — Try one question per document. Show the retrieved passage beside the final answer and explain how it supports the citation.

## Data and evaluation

Use the [loan dataset](access_bank_loans.csv) and [sample case](example_case.json). Check the dataset for missing, duplicate or implausible values. Report any issues and preserve the original data.

- Use the six case fields plus `debt_ratio` in the same order for training and prediction. Divide the requested amount by twelve times monthly income and round to three decimal places. The sample gives 0.5. Ratios can exceed 1.
- Require positive amounts, positive whole age, whole scores from 300 to 850 and nonnegative whole counts. Employment years cannot exceed age. Reject missing or invalid values.
- Predict `high_risk`. Exclude the target itself and `default_amount`, an outcome that would be unknown when entering a new case.
- Use a stratified 80/20 split with seed 42. Compare your model with an always-zero baseline on the same held-out rows. Explain how many higher-risk cases each missed. There is no minimum accuracy.

**Why compare with a baseline?** Only 36 of the 500 rows are labelled higher risk. Always predicting class 0 would score 92.8% across the full dataset while missing every higher-risk case. Use your own test results to explain which mistakes your model makes and how often.

## Submit and present

Run [checks A–G](REVIEW.md#acceptance-tests) and complete [REVIEW.md](REVIEW.md) with observed results, setup instructions and six reviewed PR links. Each member demonstrates one contribution and one check. Finish with a cited answer from each document and a verified prediction in the same session.

Submit one GitHub repository URL. Include the starter materials, Python code, `requirements.txt` and `.env.example` with variable names only. Keep credentials, virtual environments and generated artifacts out of Git.

## Assessment

| Area | Points | Breakdown |
|---|---|---|
| Python fundamentals | 20 | Menu and exit 6, validation 6, reusable functions and imports 8 |
| Model training | 20 | Features and split 7, fitted and saved model 5, baseline and error analysis 8 |
| ML tool | 20 | Loads team model 5, consistent inputs 5, real agent call matching direct prediction 10 |
| Document retrieval | 15 | Fresh index of both documents 5, relevant passages 5, supporting citations 5 |
| Agent behaviour | 15 | Tool selection 5, missing cases 5, unsupported claims avoided 5 |
| Teamwork and reproducibility | 10 | Six reviewed contributions 5, clean run and completed review 5 |
| **Total** | **100** | **Both retrieval and a real classifier call are required.** |

**Optional after A–G pass** — Add a calculator tool that reuses the feature ratio calculation. Show the result and a guide citation in one answer.
