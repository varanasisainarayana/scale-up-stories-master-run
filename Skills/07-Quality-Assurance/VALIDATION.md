# Validation: Quality Assurance

- [ ] `qa_check.py` exited 0 for every render shown, or each failure is listed with the user's explicit accept.
- [ ] A contact sheet of each render was generated and opened.
- [ ] Every approval row names the item, the decision and a hash; `mr.py check-approval` prints `yes` immediately after recording.
- [ ] A changed item prints `no: changed since it was approved`.
- [ ] The summary to the user lists what was NOT checked.
- [ ] No approval row exists that the user did not give in chat.

<!-- business:v2 -->
## Business content (v2)
The QA report lists, per video: technical checks, fact-check table, label/disclosure check, hook-truth verdict, safe-zone verdict, audio verdict, and reviewer notes. No item says "assumed".
