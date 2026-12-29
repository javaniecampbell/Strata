# Strata

Run `npm ci` once, then `npm start`. Open [the workbench](http://127.0.0.1:8731/) or [Evaluations](http://127.0.0.1:8731/evals/index.html). Requires Python 3.11+, Node.js and Poppler's pdftotext on PATH. This is a single-user loopback app. Keep it off public networks.

## Compare revisions

- The initial project reads docs/. Import accepts selectable-text PDFs, Markdown and UTF-8 text up to 25 MB each. Enter a new project name to create projects/<name>/. Raw files stay local. Existing filenames cannot be overwritten. Identical content appears once.
- Revision order uses the first Version number near the beginning of a document, falling back to natural filename order. Original and Revised default to the last two. Click a document title to verify the source. Click a line number for its PDF page.
- Side by side aligns extracted nonblank lines against the original with SequenceMatcher and highlights changed words. J and K navigate changes. Start walkthrough groups consecutive changes in one section. Converged groups identical text across revisions at each original anchor. Strikethrough indicates absence from the latest revision. Hover a change for per-version evidence.
- PDF wrapping, tables and moved paragraphs can produce apparent edits. Line numbers are sequential after whitespace normalization and removal of recurring policy headers and footers. Section detection is heuristic. Replacement blocks pair lines by position. Insertions are grouped at original anchors in target order. Images, scans, layout, signatures and handwritten edits require checking the source.

## Review agent

The server reads AZURE_FOUNDRY_KEY from the environment. Optional AZURE_FOUNDRY_HOST is the resource hostname without protocol. AZURE_FOUNDRY_DEPLOYMENTS is a comma-separated override. No key is stored in the UI. Azure calls use the OpenAI-compatible v1 Chat Completions endpoint.

Counts, walkthrough and comparison run locally. Selecting an assistant prompt or sending a question sends the question, section names and retrieved evidence to the configured Azure resource. Check document permissions before using cloud review. Each request is independent. Citation buttons use aligned row IDs and jump to the revision-specific source lines. Check factual claims against those lines.

Dynamic exposes a scoped read-only tool registry for the model to select from. Context-first supplies local evidence before model selection. Summaries receive counts and section samples, questions receive nearby rows. Both enforce argument schemas locally, cap model turns at six, validate citation IDs and show call results. Samples may omit important changes.

## Reusable evaluation project

1. Run `pwsh -NoProfile -File evals/refresh.ps1` after deployment changes. It reads Azure CLI metadata and updates the local candidate list. Some deployments may not support this API or tools.
2. Edit [cases.jsonl](evals/cases.jsonl) with synthetic or authorized examples. Use unique IDs, before and after arrays, question, expected keywords, optional forbidden keywords, exact zero-based aligned row IDs, optional focus and dev or test split. Keep test material out of development and training.
3. Choose **New run** in Evaluations. Review the cases, deployments and strategies before running. A run incurs Azure charges. For CLI use `python evals/bench.py --models gpt-4o gpt-4.1 --pipelines dynamic context-first`. Three evaluations can run concurrently. Avoid simultaneous CLI and dashboard runs.
4. Inspect failures, trace evidence and compare latency and usage. Runs are saved in evals/runs/ with agent and suite hashes. A pass checks keyword presence, exclusions, exact citation sets and tool use. These simple checks cannot establish factual accuracy. Compare larger representative suites and repeated runs before making a production choice.
5. **Use in review** applies a deployment and pipeline in this browser. **Inspect** allows approval or revocation of passing dev examples. **Export approved** downloads chat JSONL with one approved example per case ID, preferring newer runs. It excludes test cases and does not launch training. Review the resulting examples, remove sensitive data, and check the chosen model's training format before use.

## Verification

`python -m unittest -v` checks the supplied PDF fixture, project isolation, citation retry and export safeguards. For local browser checks, run `npx playwright install chromium` then `npm test` against a running server with the sample policy and at least one benchmark. CHROME can specify an existing Chromium executable. The test saves two local screenshots. `python check_azure.py` is a separate billable smoke test using synthetic text only.
