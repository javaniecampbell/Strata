# 04 · Benchmark, inspect and export

**Owner** — evaluation lead. **Prerequisites** — reviewed cases, an approved Azure deployment and an agreed budget. The dashboard screenshots use illustrative fixture results.

## SOP 04.1 · Plan and launch

1. Complete [Azure setup](01-setup.md). Open [Evaluations](http://127.0.0.1:8731/evals/index.html) and choose **New run**. An empty dashboard is normal before the first run.
2. Choose the suite. Start with **Synthetic** to validate connectivity, or select the custom suite from [guide 03](03-cases.md). **Private excerpts** appears only when its local file exists.
3. Choose deployments that passed a recent tool probe. Check both strategies to compare them on the same inputs. Dynamic lets the model request evidence. Context-first supplies nearby rows first and permits additional calls.
4. Expand **Review cases**. Confirm the data may be transmitted to each selected deployment. Hold the suite, scoring logic and model versions constant when comparing results.
5. Compute the work before submitting. Five cases × two deployments × two strategies equals 20 evaluations. Each can take up to six model turns. The run button is unavailable above 200 evaluations or with zero combinations.
6. Choose **Run** once. Keep the Python process running. The page refreshes progress every two seconds. Selecting a different historical run changes the view. It does not stop the active run.

![Selecting the suite, deployment and strategy](../assets/public/new-run.png)

## SOP 04.2 · Read the dashboard

1. Select the suite and timestamp in **Run history**. Require **Completed** and a matching completed and planned count before choosing a winner. Record the suite hash, agent hash and reused count if present.
2. The leaderboard sorts by pass rate and then mean latency. Look at denominators, failures, errors, tokens and tool calls. An asterisk means usage excludes errored responses. Token volume alone does not measure cost.
3. Set **Rows** independently for the leaderboard and case results. Choose 5, 10, 25 or 50. Use **Previous**, **Next**, « or » to move within that table. The range shows which results are visible.
4. Filter **Case results** to **Failed** or **Passed**. Filtering returns to the first results page and leaves the full leaderboard intact.
5. Choose **Inspect** on a row. Review each check, expand **Source and expected answer**, and open the tool trace. A passing case requires all expected terms, no forbidden terms, the exact citation set and tool evidence. Inspect the prose for misinterpretation even on passes.

![Deployment and pipeline ranking](../assets/public/evaluations.png)

![Second page of case results](../assets/public/pagination.png)

![Inspecting the answer and reference case](../assets/public/inspect.png)

## SOP 04.3 · Decide and repeat

1. Separate transport errors from reasoning errors. Note throttling, missing evidence, unsupported claims, correct facts with incorrect citations and ambiguous questions separately.
2. If two models pass the same cases, compare latency and actual provider pricing at representative volume. Repeat close results to estimate variability. Treat tests used for adjusting the agent as development data for the next cycle.
3. Click **Use in review** to apply a configuration to this browser. Reopen Settings in the workbench to verify the model and strategy.
4. For reproducible CLI runs, execute the following from the repository root. These commands incur usage. The second command assumes you created the named suite.

```sh
python evals/probe.py
python evals/bench.py --models verified --pipelines dynamic context-first --suite release-review
```

5. The CLI prints the run ID. Reports are stored in ignored `evals/runs/`. To reuse matching prior results, append `--reuse RUN_ID` to the benchmark command. This requires a completed run and the same agent hash. Unchanged cases retain their measurements except HTTP 429 responses, which are retried. Approvals are cleared in the new run. For model redeployments, scorer changes or timing studies, start fresh.
6. Record the rationale for the choice, sample size, known weaknesses and input version. Never publish the raw report without reviewing all embedded source text.

## SOP 04.4 · Approve an export

1. Filter to passed results in a completed run. Inspect a **dev** case. Independently compare the answer, sources and row IDs. Reject unsafe, unlicensed or low-quality material by leaving it unapproved.
2. Select **Approve for training**. Confirm the count in **Export approved**. Held-out tests and failed results do not offer approval.
3. To correct an approval, inspect it again and select **Revoke approval**. Check other runs for an older approval of the same ID.
4. Choose **Export approved**. The download contains chat JSONL across run history, with one approved answer per case ID, preferring the newest approved run. It contains source text. Save it only in authorized storage.
5. Check every record for privacy, factual accuracy, licensing and target model format. Keep held-out tests separate. This operation does not submit a fine-tuning job.

[Handbook](README.md) · [Next — integrations](05-integration.md)
