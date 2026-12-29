# 05 · Third-party implementation and acceptance

**Audience** — integrators, document providers and independent acceptance testers. **Boundary** — Strata is a local single-user application. Its HTTP routes are internal and can change between releases. Prefer file exchange for handoff.

## SOP 05.1 · Deliver a clean installation

1. Agree on a reviewed Git revision, supported workstation, document formats, data owner, cloud authorization and retention period.
2. Deliver a clean clone of the approved revision. Supply the [installation guide](01-setup.md), [release notes](../CHANGELOG.md), [sample files](../examples/release-handbook/) and [case template](../evals/template.csv). Exclude local settings, private projects, actual results, access keys, dependency caches and approved exports.
3. Ask the recipient to provision their own credentials through their secure channel. When cloud review is not in scope, omit credentials entirely.
4. Complete the acceptance exercise below on a clean profile. Share the record of outcomes with the owner through the agreed channel.

## SOP 05.2 · Prepare incoming material

1. Group editions of the same document under one project name. Provide a manifest with title, revision, filename, source owner and approved use.
2. Use a unique filename for each edition. Prefer consistent text encoding, headings and a “Version” marker. Remove signatures, identifiers and unrelated appendices from evaluation excerpts when they are unnecessary.
3. Verify the PDFs have selectable text. Preserve the signed originals separately. Upload a working copy for review. Check a random sentence on at least two source pages against extracted text.
4. For case exchange, follow [the field and split rules](03-cases.md). Use a stable organization prefix on every case ID. UTF-8 CSV, TSV and JSONL are accepted. If spreadsheet software interprets text as a formula, import cells explicitly as text.
5. Deliver only the approved subset. The receiving operator previews the file, compares the count against the manifest, and appends it once.

## SOP 05.3 · Local integration smoke test

Start the app first. This example reads a synthetic project and previews a case. It makes no model call and does not append a case. Use PowerShell 7 on the same workstation.

```powershell
$base = 'http://127.0.0.1:8731'
$projects = Invoke-RestMethod "$base/projects"
$sample = $projects | Where-Object name -eq 'Release handbook'
$sample.docs.Count
$review = Invoke-RestMethod "$base/data?project=Release%20handbook&ids=0,2,3"
$review.docs.name
$review.rows.Count
$preview = @{
    name = 'partner-demo'
    format = 'form'
    save = $false
    content = @{
        id = 'partner-check-1'
        before = 'Window 30 minutes'
        after = 'Window 60 minutes'
        question = 'How many minutes now? Use digits.'
        expected = '60'
        rows = '0'
        split = 'test'
    }
} | ConvertTo-Json -Depth 5
Invoke-RestMethod "$base/cases" -Method Post -Headers @{Origin=$base} -ContentType 'application/json' -Body $preview
```

Expect four sample editions, three selected names, a positive aligned row count and a normalized preview. For a nonstandard port, change both the URL and Origin together. An Origin check is not user authentication. Do not expose these routes through an external proxy.

| Local route | Purpose | Handling |
| --- | --- | --- |
| GET /projects | Project names and document catalog | Contains filenames |
| GET /data?project=…&ids=0,2 | Selected revision metadata and aligned lines | Use current zero-based catalog indices |
| GET /source?project=…&i=0 | Read source bytes | Treat as sensitive |
| POST /upload?project=…&name=… | Raw file body | Writes a new file, fails on collisions |
| GET /cases or /cases?suite=… | Suite list or full cases | Inputs may be private |
| POST /cases | name, format, content, save | Preview by default. Boolean true appends |
| GET /dashboard?run=…&page=2&size=10&result=fail | Full-run ranks and one results page | Page starts at 1. Use the returned index for detail |
| GET /dashboard?run=…&item=10 | One historical result | Includes source text and tool calls |
| POST /ask and POST /run | Cloud review and benchmarks | Billable operations. Obtain authorization first |
| POST /approve and GET /training | Approval and JSONL download | Restricted training workflow |

## Acceptance record

| Check | Expected outcome |
| --- | --- |
| Sample project on a fresh checkout | Four editions and no private files |
| Two and four edition review | Aligned columns, source links and converged provenance |
| Preview and duplicate rejection | No write before append. Duplicates leave the prior count unchanged |
| Dashboard and approval | Correct item after pagination. Held-out examples cannot be approved |
| Restart | Local data persists without changing the sample originals |

Record the commit, platform, sample IDs, checks performed, deviations, reviewer and date. Use synthetic screenshots only. For an offline acceptance test with fixture reports, follow [the browser test instructions](07-development.md).

[Handbook](README.md) · [Next — operations](06-operations.md)
