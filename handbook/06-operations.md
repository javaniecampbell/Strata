# 06 · Operator runbooks

**Owner** — local administrator or support engineer. Keep evidence in approved storage. Never attach raw PDFs, keys, exported JSONL or complete HTTP responses to a public issue.

## RB-01 · Start, check health and stop

1. Open the repository root and run `git status -sb`. Identify unexpected changes before starting. Use the owner’s intended revision.
2. Run `npm start`. Open Projects and Evaluations. In another PowerShell terminal, perform these read-only checks.

```powershell
$base = 'http://127.0.0.1:8731'
(Invoke-WebRequest "$base/").StatusCode
(Invoke-WebRequest "$base/evals/cases.js").StatusCode
(Invoke-RestMethod "$base/dashboard?page=1&size=10").count
Get-NetTCPConnection -LocalPort 8731 -State Listen | Select-Object LocalAddress,OwningProcess
```

3. Expect two HTTP 200 responses. A fresh installation may have no count yet. The listener should be on 127.0.0.1.
4. Before shutdown, confirm no benchmark is running. Stop the foreground server with Ctrl+C. For a hidden instance, verify the listener PID and command line belong to this checkout before stopping that exact process.
5. If the browser still shows old controls after a change, restart Python and reload the tab. JavaScript and Python routes must be from the same revision.

## RB-02 · Troubleshoot import and comparison

| Symptom | Diagnosis and recovery | Verify |
| --- | --- | --- |
| Port already occupied | Identify the listener. If unrelated, choose another PORT and update browser bookmarks. | Projects opens on the chosen port |
| PDF import fails | Check `pdftotext -v` in the server shell. On Windows, run `Get-Command pdftotext -All` and prioritize Poppler. Restart after changing PATH. | Import a non-sensitive selectable-text PDF |
| No selectable text | Check whether the PDF is a scan or encrypted. Obtain an authorized searchable copy. | Select a sentence in the source viewer |
| Fewer revisions than files | Check byte-identical copies and previously imported names. Import a genuinely different edition. | At least two unique revisions appear |
| Unexpected line changes | Inspect source page breaks, tables, repeated headers and moved paragraphs. Review the exact source. | A human verifies the substantive change |
| Wrong project after adding files | Reopen Projects and select the intended filenames. Catalog indices can change when an earlier edition is added. | Header versions match the intended review |
| Sample folder incomplete | Back it up, then use Add files to restore missing editions from the tracked examples. | All four distinct editions appear |

## RB-03 · Repair a failed case import

1. Record the suite name, saved count and reported row number. Reopen **View saved cases** before repeating a timed-out request.
2. Verify the CSV delimiter, text encoding and header. For JSONL, ensure every nonempty line holds a complete JSON object. Use a fresh ID for each case.
3. For an out-of-range citation, align the case in isolation. Count from zero. Focus and citations must refer to existing rows.
4. Correct the complete batch and preview again. If the server already saved it, avoid submitting it again. The save uses a temporary file and replaces the destination after validation.
5. If the suite file itself is malformed, stop the server, preserve the file and restore a validated backup. Never replace a working suite with an unverified copy.

![Duplicate case recovery screen](../assets/public/duplicate.png)

## RB-04 · Diagnose cloud and benchmark failures

1. Collect only the status code, timestamp, case ID, pipeline, deployment alias and run ID in a restricted log. Inspect actual messages locally.
2. For HTTP 401 or 403, check that the session key belongs to the configured hostname and that the operator has access. Replace credentials through the approved secret channel and restart. Never print the key.
3. For 400, 404 or 422, verify the exact deployment alias and supported route. Run the synthetic probe only with approval. Compare the response adapter with the deployment's tool and token settings.
4. For 429, allow quota to recover and reduce the number of simultaneous configurations. Reuse a completed run as described in [guide 04](04-evaluations.md). Do not continuously retry.
5. For tool-budget exhaustion or missing evidence, inspect the arguments and context. Confirm the expected fact actually appears in the uploaded excerpt. Compare context-first with dynamic on the same case.
6. If a run stops advancing, check its server terminal. An interrupted process may leave an incomplete report. Preserve it and start a fresh authorized run after recovery. The app does not resume interrupted jobs automatically.
7. Confirm recovery with one synthetic case before considering another full, billable run.

## RB-05 · Back up, restore and roll back

1. Stop writes and wait for active evaluations. Record `git rev-parse HEAD`, installed versions and the last completed run ID.
2. Copy the directories below, when present, to an access-controlled encrypted backup outside the repository. Preserve their relative paths. Include approved exports separately according to the retention policy.

| Path | Data |
| --- | --- |
| docs/ and projects/ | Local source documents and working examples |
| evals/private/ | Private cases, custom suites and probe status |
| evals/runs/ | Reports, evidence and approval decisions |
| evals/deployments.json and foundry.local.json | Optional site-specific configuration |

3. Compare source and backup file counts and hashes. In PowerShell, `Get-FileHash -Algorithm SHA256 -LiteralPath PATH` calculates one file digest. Do not store a backup manifest in Git.
4. Restore into a separate clean checkout at the recorded commit. Copy the backed-up directories into the empty checkout **before** first launch. Reconfigure keys through the secret manager.
5. Start on an unused port. Verify source counts, the most recent completed report, case totals and export approval counts. Open one representative comparison. Keep the old installation until the owner accepts the restore.
6. For a regression, use a separate checkout of the last compatible reviewed commit and its matching backup. Run the offline tests first. The original v1.0.0 tag lacks newer case and dashboard features. Never reset a working repository or overwrite live data as an upgrade shortcut.

## RB-06 · Suspected disclosure

Stop publishing and cloud requests. Restrict access to the affected artifact, notify the data owner, rotate exposed credentials through their owner and follow the incident process. Preserve evidence in restricted storage. Removing a file from the current Git tree alone leaves prior commits intact. Any public-history rewrite or destructive cleanup needs explicit owner approval.

[Handbook](README.md) · [Next — development](07-development.md)
