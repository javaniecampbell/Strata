# Strata

**Compare document revisions, trace each change to its source, and measure how well an AI reviewer explains it.**

Strata is a local workbench for policy, engineering and operations teams. Select two or more revisions, inspect the edits in aligned columns, or collapse the entire history into one annotated document. When you need an explanation, the assistant can retrieve individual lines and show the tool calls behind its answer.

[Latest release](https://github.com/javaniecampbell/Strata/releases/latest) · [Documentation site](https://javaniecampbell.github.io/Strata/) · [Project records](records/README.md) · [Handbook and SOPs](handbook/README.md) · [Release notes](CHANGELOG.md) · [Quick start](#quick-start) · [Screenshots](#screenshots) · [Review agent](#review-agent) · [Evaluation lab](#evaluation-lab) · [Contributing](CONTRIBUTING.md)

![Two release handbook revisions with word-level edits, section counts and a guided walkthrough](assets/public/review.png)

## Quick start

Install Python 3.11 or later and Node.js 22 or later. For PDF imports, install [Poppler](https://poppler.freedesktop.org/) and put `pdftotext` on your PATH. The built-in sample uses Markdown and runs without cloud credentials.

```sh
npm ci
npm start
```

1. Open [Projects](http://127.0.0.1:8731/) and choose **Try a sample project**. Strata copies the [four Release handbook editions](examples/release-handbook/) into a local project on first launch. Existing projects are left untouched.
2. Select two or more editions and click **Compare versions**. Use the **versions** button to change the selection during review.
3. Press **J** or **K** to move between changes. Click a line number to inspect the original source. Hover a changed line for version and page references.
4. Drag the outline or assistant edge, or drag between version titles. Tab to a divider and use the arrow keys for precise adjustments. Double-click or press Enter to reset.
5. Switch to **Converged** to follow a requirement across revisions. **Start walkthrough** groups adjacent edits within a section.

To use your own documents, choose **New project** and drop in searchable PDFs, UTF-8 text or Markdown files up to 25 MB each. Identical files appear once. Revision order uses a version number near the beginning of the document when available, with natural filename sorting as a fallback.

## Screenshots

### Select revisions

The project library shows source filenames and lets you compare nonconsecutive revisions. The earliest selected revision is the baseline. Two-column comparisons also support swapping sides.

![Project selector with four document revisions and an upload action](assets/public/projects.png)

### Read a complete revision history

A strikethrough marks wording absent from the latest selected revision. Version labels identify which editions contained each variant. Only selected editions participate in the view and assistant tools.

![Four revisions combined into one history with inline provenance](assets/public/converged.png)

### Compare models and pipelines

Inspect a case to see the question, expected evidence, response and tool trace. Use **Use in review** to apply the chosen configuration in this browser.

![Evaluation dashboard with illustrative metrics for four configurations](assets/public/evaluations.png)

All screenshots come from a disposable sample workspace. Dashboard numbers shown here are illustrative fixtures. Real runs and source documents stay outside version control.

## Review agent

Set these environment variables before starting the server. The browser never needs the Azure key.

| Variable | Purpose |
| --- | --- |
| `AZURE_FOUNDRY_HOST` | Foundry resource hostname without scheme or path |
| `AZURE_FOUNDRY_KEY` | Resource key supplied through your environment |
| `AZURE_FOUNDRY_DEPLOYMENTS` | Optional comma-separated deployment names overriding local discovery |
| `PORT` | Optional loopback port, default 8731 |

**Dynamic** lets the model select read-only tools for section counts, search, samples and neighboring lines. **Context-first** supplies nearby evidence up front for questions or section counts and samples for summaries. The model can request additional evidence under either strategy.

The server validates tool arguments and citation IDs, limits model turns and exposes retrieved evidence for inspection. Bracketed IDs refer to aligned rows. Click a citation to navigate to the underlying version-specific line. A matching ID alone cannot guarantee the model interpreted the source correctly.

## Evaluation lab

The [dashboard](http://127.0.0.1:8731/evals/index.html) ranks configurations by pass rate, then mean latency. It records token usage, tool calls, errors and per-case results. Sampling, responses and pricing vary between deployments. A small suite is useful for finding regressions and cannot predict performance across all documents.

### Add cases without changing past runs

Open **Case library**. Create a named local suite, add one case, paste spreadsheet rows or upload a [CSV template](evals/template.csv), TSV or JSONL file. Preview the normalized records, then append them. Select your suite in **New run**. See [case authoring](handbook/03-cases.md) for evidence IDs and split rules.

![Single-case editor with preview and append controls](assets/public/single-case.png)

The leaderboard and case results have independent page sizes. Filter failed results, then inspect the source lines, answer and tool trace. See [the evaluation SOP](handbook/04-evaluations.md) for the scoring rules.

### Run an experiment

With Azure CLI authenticated, refresh the local deployment catalog if you have not configured deployment names directly.

```powershell
pwsh -NoProfile -File evals/refresh.ps1 -ResourceGroup YOUR_GROUP -Account YOUR_ACCOUNT
```

The following commands make billable Azure requests. The first verifies function calling with a synthetic prompt. The second runs both pipelines on the verified deployments.

```sh
python evals/probe.py
python evals/bench.py --models verified --pipelines dynamic context-first --suite synthetic
```

- Start with the [synthetic cases](evals/cases.jsonl). For private work, create `evals/private/cases.jsonl` with the same schema and select the private suite in **New run**.
- Each case supplies a unique ID, ordered before and after arrays, a question, expected terms, optional forbidden terms, exact zero-based aligned row IDs and a development or test split. Use `focus` to set the initial evidence row.
- A pass requires the expected terms, no forbidden terms, the expected citation set and a tool trace. Inspect responses manually for factual accuracy.
- To repeat a corrected suite, append `--reuse RUN_ID`. The runner reuses unchanged case and configuration results when the agent hash matches and retries HTTP 429 errors. Start fresh after changing the scoring logic or redeploying a model.
- Only passing development cases can be approved for export. **Export approved** writes chat JSONL, deduplicated by case ID. Held-out tests stay excluded. Review the examples and target model requirements before any training.

## Architecture

| Component | Responsibility |
| --- | --- |
| [Local server](server.py) | File imports, PDF extraction, sequence alignment, provenance and loopback HTTP |
| [Projects](home.js) and [review](app.js) | Revision selection, word highlighting, navigation and source links |
| [Agent](agent.py) | Scoped retrieval tools, Azure requests and citation checks |
| [Runner](evals/bench.py) and [dashboard](evals/ui.js) | Concurrent evaluation, scoring, history and approval-based export |

Strata uses Python's standard library, browser JavaScript and locally served Lucide icons. The alignment engine compares normalized nonblank text against a common baseline and merges insertion sequences at shared anchors. PDF reflow, tables and moved paragraphs can create apparent edits. Scanned pages need OCR. Check the originals for signatures, diagrams and layout.

## Privacy and development

Run this single-user app on loopback only. Imports, manual comparison and walkthroughs run locally. Assistant requests send questions and retrieved excerpts to your configured Azure resource. Benchmarks send case prompts and evidence to each selected deployment. Confirm permission before using sensitive material. Local documents and run histories are stored unencrypted.

```sh
python -m unittest discover -v
npx playwright install chromium
npm test
```

Browser tests use an isolated local server and sample data. [CI and release procedures](handbook/08-ci-release.md) cover the GitHub Actions and Azure Pipelines matrices and required PR checks. See [Contributing](CONTRIBUTING.md) for Git Flow, Conventional Commits, Lefthook, CI and screenshot regeneration.
