# Strata release notes

<a id="unreleased--changes-since-v100"></a><a id="unreleased-changes-since-v100"></a>

## v1.1.0 · Multi-version review and evaluation tools

### For reviewers

- Resize the outline and assistant in both views. Drag between version titles or use the keyboard to rebalance adjacent columns. The browser remembers your layout. [Panel controls](handbook/02-review.md)

- Walkthrough steps now list every source reference, including groups longer than five lines.

- The landing page supports project creation, file uploads and selecting any two or more unique revisions. The bundled Release handbook has four fictional editions.
- Side by side aligns multiple revisions. Converged, section counts, the walkthrough and the assistant use the same selection.
- Evaluation results and rankings now have independent page sizes and navigation. Filters preserve the full leaderboard. Inspect opens the original result even after changing pages.

### For case authors and evaluation leads

- Case library opens in a separate right-hand panel. Preview individual cases, paste spreadsheet rows or upload UTF-8 CSV, TSV and JSONL. A rejected batch leaves the saved suite unchanged.
- Custom suites reside under evals/private/suites/. Synthetic and existing private fixtures are read-only in the editor.
- Tool probes, additional Azure route handling, private benchmark suites and reuse of unchanged results support repeatable comparisons. Raw reports include sensitive evidence and remain local.
- The browser requests only the selected result page and opens detailed traces on demand. The legacy reports endpoint remains available for existing local clients.

### For maintainers

- The [public documentation site](https://javaniecampbell.github.io/Strata/) adds search, a derived request index and a map from earlier development references to public commits.

- [Project records](records/README.md) connect requests, session events and version history. The commit and PR guards check append-only updates.

- GitHub Actions and Azure Pipelines use aligned Linux, Windows and macOS jobs. PR checks validate source history. Branch protection requires administrator configuration.
- Lefthook checks source, documentation, commit subjects, unit tests and the isolated browser workflow. The private PDF integration test is opt-in.
- The [handbook](handbook/README.md) adds installation, review, case authoring, evaluation, third-party integration, incident response, development and release procedures.

### Upgrade and rollback

1. Stop the server and follow [RB-05](handbook/06-operations.md). Keep existing project directories, private cases and reports outside Git.
2. Install the reviewed checkout, run `npm ci --ignore-scripts`, reinstall Lefthook for development and restart the server. Existing reports require no manual conversion.
3. Reload the browser. Check the sample and an older report. A new custom suite is written only after the first successful append.
4. If needed, restore the previous compatible checkout and matching backup. Older clients cannot manage custom suites.

### Known limits

Excel workbooks must be exported to CSV or TSV. A custom suite holds 200 cases. A cloud run accepts at most 200 case/model/pipeline combinations. Pagination reduces browser payloads, while the server still reads local report files to compute history and approvals. Cloud model behavior and latency can vary. The UI has no built-in user authentication.

## v1.0.0 · Initial local baseline

The initial tag contains the two-version review workbench, converged view, line navigation, Azure tool-assisted explanations, synthetic evaluations, the first dashboard and approval-based JSONL export. The tag preserves the original implementation before the later workspace and evaluation changes.
