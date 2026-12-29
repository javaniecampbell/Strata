# 03 · Author and import evaluation cases

**Owner** — evaluation author. **Output** — a named, append-only local suite. Saving a suite uses no Azure requests. Opening **New run** and submitting it is a separate operation.

## SOP 03.1 · Define a reliable case

1. Choose a single decision the model should make. Prefer a question with a testable answer. Use the minimum before and after lines that provide enough context.
2. Determine the aligned evidence rows. Start at **0** within the case. For example, an unchanged heading followed by an edited sentence gives the sentence row **1**. A newly inserted line takes its own row. A row shared by both sides counts once.
3. Decide which terms must be present. For “2 percent” use `2 | percent` if both words matter. A forbidden term fails even in a negated phrase. Avoid forbidding an old value if the question requests both values.
4. Choose **test** for held-out evaluation. Use **dev** only for examples that a reviewer may approve for a training export. Keep test examples out of prompts used to tune the model.
5. Choose a unique case ID. IDs are checked across all available suites without regard to case. Include a revision suffix when changing a previously used example.

## SOP 03.2 · Add one case

1. Go to [Evaluations](http://127.0.0.1:8731/evals/index.html) → **Case library**. The right panel is separate from historical results.
2. Type `release-review` into **Destination suite**, or choose an existing custom suite. **View saved cases** shows its prior entries. The original synthetic and private suites are read-only here.
3. In **Single case**, enter the following example.

| Field | Example |
| --- | --- |
| Case ID | rollback-limit |
| Split | Test · held out |
| Question | What is the new rollback threshold? |
| Before | Roll back at 5 percent. |
| After | Roll back at 2 percent. |
| Expected terms | 2 \| percent |
| Forbidden terms | Leave blank |
| Evidence row IDs | 0 |
| Focus row | 0 |

4. Choose **Preview**. Expand the case ID and verify the normalized source arrays, expected terms, evidence rows and split. No file has changed yet.
5. Choose **Append cases**. Confirm the success message and saved count. Repeat for the next case. Close the panel after saving. Closing with an unsaved draft discards it.

![Single case preview in the right panel](../assets/public/single-case.png)

## SOP 03.3 · Append multiple spreadsheet rows

1. Download the [CSV template](../evals/template.csv). Open it in your spreadsheet editor. Keep one case per row. Column order without a header must match the template.
2. Use the table below to populate two additional rows. Leave the last field empty. Copy the cells as a rectangle, including the header if you changed the order.
3. Choose **Paste rows**. Paste the tab-separated content. Use a vertical bar between separate source lines, terms or row IDs in one cell. Use JSONL for literal vertical bars in source strings.
4. Preview and verify the number of incoming rows and the total after append. Save once. A preview becomes invalid after you edit the destination or input.

| id | before | after | question | expected | rows | focus | split | forbidden |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| old-owner | Owner is QA | Owner is Support | Who now owns it? | Support | 0 | 0 | test | |
| new-window | Monday | Tuesday | Which day now? | Tuesday | 0 | 0 | test | |

![Pasted spreadsheet rows before append](../assets/public/paste.png)

## SOP 03.4 · Upload a batch

1. Use the unmodified template for two more sample cases, or export your prepared sheet as UTF-8 CSV or TSV. A native XLSX workbook must be saved as CSV or TSV first. CSV fields with commas must be quoted.
2. Alternatively, use one JSON object per line in a JSONL file. Here is a separate example.

```json
{"id":"support-hours","before":["Support","Open 8 hours"],"after":["Support","Open 12 hours"],"question":"How many hours now? Use digits.","expected":["12"],"rows":[1],"focus":1,"split":"test","forbidden":[]}
```

3. Choose **Upload**, select one file of up to 2 MB, then **Preview**. Expand at least the first and last cases. Check that source text has the intended line boundaries.
4. Click **Append cases**. For the walkthrough, one manual case, two pasted cases and two template cases should yield **five**. Reopen the suite and check the saved list.
5. Open **New run** and select `release-review`. Review the case preview before sending any data.

![Bulk import with validated cases](../assets/public/bulk.png)

## Validation and recovery

- Suite names use 1–64 lowercase letters, digits, hyphens or underscores, starting with a letter or digit. Case IDs allow up to 80 letters, digits, dots, hyphens or underscores, starting with a letter or digit.
- Before and after must differ. Either side may be empty. Each side accepts 200 lines, up to 500 characters per line. Supply a question of at most 1,800 characters and at least one expected term.
- Evidence rows and focus must be valid zero-based positions after alignment. The default split is test. The default focus is 0.
- The suite limit is 200 cases. A run separately caps the product of cases, models and strategies at 200. Split larger datasets by purpose.
- A malformed or duplicate row rejects the whole batch. Confirm the saved count is unchanged, correct the specified row, preview again and append. If correcting an already saved case, create a replacement suite with new unique IDs so the old case is excluded from future runs. Prior results keep their original inputs.
- Custom suites live in `evals/private/suites/`. The UI has no delete or overwrite command. Follow the [backup procedure](06-operations.md) before administrative maintenance.

![Duplicate detection before saving](../assets/public/duplicate.png)

[Handbook](README.md) · [Next — evaluation runs](04-evaluations.md)
