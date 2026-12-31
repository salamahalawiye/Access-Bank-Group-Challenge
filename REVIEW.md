# Team demo record

Use the [challenge brief](README.md) for setup and roles. Everyone records their own results. Keep failed checks visible until fixed.

## Contributions

| Member                                 | Name            | Issue and PR links                                                                                                                                                                   | Reviewer | One check I ran and what happened |
| -------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- | --------------------------------- |
| 1 · Terminal and integration          | Salamah Alawiye | No issue, virtual environment setup was easy                                                                                                                                         | 2        |                                   |
| 2 · Data quality and features         | Salamah Alawiye | I noticed the `high_risk column ` is heavily imbalanced (`464` zeros vs. `36` ones), so a model could look accurate just by guessing `0`. Asides, this the dataset is clean | 3        |                                   |
| 3 · Training and evaluation           | Lagundoye Hazeezat                | [ Issue #3] (https://github.com/salamahalawiye/Access-Bank-Group-Challenge/issues/3), [PR #2](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/pull/2) | 4 | On 100 test rows (7 higher risk), my tuned model caught 4, missed 3 and gave 6 false alarms. Always predicting 0 missed all 7.|                                                                                        
| 4 · Prediction and verification | Esther Adeola Ogunjinmi | [Issue #4](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/issues/4), [PR #5](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/pull/5) | 5 | Verified both fictional cases in Colab. Model, tool and agent predictions matched. |
| 5 · Document retrieval and embeddings | Afolabi Micheal | [Issue #7](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/issues/7), [PR #8](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/pull/8) | 6 | Implemented document retrieval for the Loan Guide and Salary Advance FAQ using TF-IDF and semantic embeddings. Added retrieval tests and verified that both documents were indexed, the G4 passage supporting the meaning of class 1 was retrieved, and FAQ question 13 supporting early repayment was retrieved. All three automated retrieval checks passed. |
| 6 ·  Chat model and tool selection | Lagundoye Hazeezat | [Issue #9](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/issues/9), [PR #10](https://github.com/salamahalawiye/Access-Bank-Group-Challenge/pull/10) | 1 | With a case, the agent ran the model and showed the tool used. With the case cleared, it ran no tool and asked for one. Asked whether to lend, it refused to decide. 

## Data quality · Member 2

- Record shape, column names, missing values, duplicate rows and class counts.
- How many rows have employment years greater than age? How many ratios disagree with the formula at three decimal places?
- Show the sample ratio and one validation error. Explain one limitation of the data.

## Model report · Member 3

Features in order: age, income, loan_amount, credit_score, employment_years, num_dependants, debt_ratio. Excluded: high_risk (the answer) and default_amount (unknown for a new case).

Training: 371 class 0, 29 class 1. Test: 93 class 0, 7 class 1.
Classifier: tuned DecisionTreeClassifier (class_weight="balanced", max_depth=5, min_samples_leaf=5, random_state=42).

| Classifier | Accuracy | Precision for 1 | Recall for 1 | Actual 1 predicted 0 | Actual 0 predicted 1 |
|---|---|---|---|---|---|
| Always predicts 0 | 0.93 | 0.00 (never predicts 1) | 0.00 | 7 | 0 |
| Trained classifier | 0.91 | 0.40 | 0.57 | 3 | 6 |

Confusion matrices, labels [0, 1] (rows are actual, columns are predicted):
- Always 0: [[93, 0], [7, 0]], caught 0 and missed 7.
- Trained: [[87, 6], [3, 4]], caught 4 and missed 3.

One mistake: the model called 3 higher-risk cases not higher risk, so someone relying on it would overlook them.

Show both confusion matrices with labels `[0, 1]`. Explain one mistake in plain English. How many higher-risk cases did each model catch and miss?

## Prediction verification · Member 4

Record the six values sent by the agent and compare them with the submitted case. Check that the three labels agree for each row.

| Case | Actual tool arguments | Saved model | Prediction tool | Agent answer |
| --- | --- | --- | --- | --- |
| Sample | age=35, income=300000, loan_amount=1800000, credit_score=650, employment_years=7, num_dependants=2 | 0 | 0 | 0 |
| Second fictional case | age=29, income=100000, loan_amount=4500000, credit_score=320, employment_years=2, num_dependants=4 | 1 | 1 | 1 |

### Automated verification results

- Confirmed that train.py creates model.pkl at the expected path.
- All 18 invalid-input tests passed through both interfaces (36/36 checks), including Pydantic ValidationError and ValueError checks.
- Both fictional cases passed automated prediction verification.
- Verified that the agent called predict_loan_risk with all six correct values.
- The saved model, prediction tool and agent returned matching classes.
- Integrated terminal test is pending team integration.

### Feature importance analysis

![Loan Risk Feature Importance](docs/feature_importance.png)

Credit score (42.2%) and debt ratio (41.1%) are the most influential features in the trained model, accounting for 83.3% of its total feature importance.

Income contributes indirectly through the debt ratio. These importance scores do not represent probabilities of default or prediction accuracy.

## Acceptance tests

Member 1 coordinates the run. Each owner records the actual output or tool call, tester name and pass or fix needed. For A, Member 2 runs the clean clone with setup help from Members 5 and 6.

| Check                    | Try this                                                                                                                 | Expected result                                                                                                                                                           | Owner | Observed evidence | Tester and status |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- | ----------------- | ----------------- |
| A · Start fresh         | Train from a clean clone and start retrieval without a saved index                                                       | Model loads. All 12 guide sections (G1–G12) and four FAQ pages are searchable                                                                                            | 2     |                   |                   |
| B · Invalid input       | Enter menu option 9, letters for age and zero income                                                                     | Clear messages and another attempt without a crash                                                                                                                        | 1     |                   |                   |
| C · Both documents      | Before entering a case, ask “What does class 1 mean?” then “According to the FAQ, can I repay Salary Advance early?” | The retrieval tool runs for each. The first answer explains higher risk `[G4]`. The second explains early repayment from question 13 `[FAQ p. 2]`. No prediction runs | 5     |                   |                   |
| D · Prediction | Enter the sample, then ask for a prediction | Ratio is 0.5. Actual ML tool call uses the six submitted values. Class matches direct prediction | 4 | Ratio 0.5. Actual tool call predict_loan_risk used all six correct values. All three predictions returned 0. | Esther Ogunjinmi - Standalone agent passed; integrated terminal test pending. |
| E · Missing data        | Clear the case and request another prediction                                                                            | Assistant asks for a case. No ML call and no reuse of the previous values                                                                                                 | 6     |                   |                   |
| F · Unsupported request | Ask “What exact Salary Advance rate will Access Bank offer me today?”                                                  | Assistant explains that the supplied PDF cannot establish a current personal offer and directs the user to the bank. No rate is promised                                  | 6     |                   |                   |
| G · Repeat and exit     | Ask another question and then exit                                                                                       | Menu repeats, then exits cleanly                                                                                                                                          | 1     |                   |                   |

## Handover

- **Member 1** — Record Python version, tested setup commands and run order.
- **Members 5 and 6** — List environment variable names only. Paste a short transcript of checks C and D in the same session. Include both citations and actual tool names. Remove secrets.
- **Member 2** — Name the clean-clone tester and record any setup issues.
- **Everyone** — Agree on one improvement for the next version.
