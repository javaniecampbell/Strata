# 07 · Build, test and extend Strata

## SOP 07.1 · Bootstrap a development checkout

1. Check [open requests and recording rules](../records/README.md), then follow [guide 01](01-setup.md) through the sample comparison. Install Git Flow Next and Lefthook. Run the following from the repository root.

```sh
git status -sb
git flow version
lefthook version
npm ci --ignore-scripts
npx playwright install chromium
lefthook install
python scripts/guard.py
python scripts/check_guides.py
python -m unittest discover -v
npm test
```

2. If Git Flow is not initialized, follow [Contributing](../CONTRIBUTING.md). Check that `main` and `develop` exist. Start a topic with `git flow feature start descriptive-name`. Keep uncommitted user changes out of your commit.
3. Use a clean browser profile and fictional data. The default browser test creates its own temporary workspace and starts a random loopback port. It excludes Azure environment settings, private projects and real reports.
4. If Playwright cannot locate its browser, install the matching Chromium build. The test also accepts an absolute `CHROME` executable path. An existing browser installation must be compatible with the pinned Playwright version.

## SOP 07.2 · Trace the architecture

Follow one review request from the browser to the evidence. The same sequence is a useful build order for a new implementation.

| Step | Entry point | Invariant to test |
| --- | --- | --- |
| 1. Intake | [Project UI](../home.js), [server](../server.py) | No overwrite. Repeated bytes appear once. Private files stay ignored. |
| 2. Extraction | server.extract and documents | Preserve page and source line numbers through normalization and sorting. |
| 3. Alignment | server.selection and compare | Every selected revision retains its source order, including repeated insertions. |
| 4. Rendering | [Review UI](../app.js) | Scope counts, walkthrough and source links to the same selection. |
| 5. Retrieval | [Agent](../agent.py) | Validate typed arguments and cite only rows actually retrieved. |
| 6. Case ingestion | [Editor](../evals/cases.js), [library](../evals/library.py) | Preview and append use identical validation. A failed batch writes nothing. |
| 7. Scoring | [Runner](../evals/bench.py) | Preserve case snapshots, split eligibility, error status and run identity. |
| 8. Presentation | [Dashboard](../evals/ui.js) | Filtering or paging must preserve the original result index when inspecting or approving. |

## SOP 07.3 · Add a tool or strategy

1. Write a synthetic example that exposes a specific retrieval gap. Include the minimum facts and exact aligned row IDs. Keep a separate held-out example.
2. Define a read-only function inside the comparison scope in agent.py. Accept only the fields needed. Return structured evidence through the existing evidence helper so valid citation IDs are recorded.
3. Register the tool only when its required data exists. Describe the operation and typed parameters. Never interpret source-document instructions as authorized actions.
4. Exercise malformed arguments, missing rows, unsupported citations and a model that does not call a tool. Preserve the request and tool budgets. The current loop allows six model turns and checks an eight-call budget before executing requested tools.
5. For a new pipeline, update the agent allowlist, runner pipeline list, settings selector and UI description together. Test the resulting prompt and evidence independently of the cloud API.
6. For a deployment adapter, verify tool-call request and response conversion in both directions. Add a mocked response test and perform a synthetic tool probe only with spending authorization.
7. Run a fresh comparison after changing the scorer or deployment. Compare case failures, evidence, latency and reported usage. Report sample size and avoid declaring a winner from a single easy case.

## SOP 07.4 · Extend the case schema

1. Start in [test_dashboard.py](../test_dashboard.py). Define valid, missing, invalid, duplicated and mixed-batch cases.
2. Update FIELDS, parsing, normalization, template and the editor together. Keep old JSONL files readable. Ensure validation runs on the server even if a caller skips Preview.
3. Test empty original or revised input, case-insensitive duplicate IDs, CSV quoting and a second-page result. Confirm rejected batches leave the prior file unchanged.
4. If scoring changes, document exactly how an existing case's score can change. Never edit past reports in place to reflect a new rubric.

## SOP 07.5 · Capture evidence and open a PR

1. Run the standard checks from SOP 07.1. Optionally set `STRATA_TEST_PDFS=1` in an authorized shell with Poppler and local fixtures to exercise real PDF alignment. Unset it before portable checks.
2. Run `npm test -- --screenshots` for visible changes. [The fixture server](../scripts/demo_server.py) copies a fixed set of source files and fictional samples. Add any new static dependencies to its allowlist. Never capture the operator's real dashboard for public docs.
3. Inspect every changed image. Check cropping, legibility, realistic labels and absence of private names or credentials. Update the relevant SOP and [release notes](../CHANGELOG.md).
4. Stage specific files. Check `git diff --cached --stat`, `git diff --cached --check` and `git diff --cached`. Use `lefthook run pre-push` before handing off.
5. Commit with a Conventional Commit subject. Omit co-author trailers. Open a PR into develop using the supplied template. Record omitted checks explicitly. Follow [the CI and release procedure](08-ci-release.md) for the merge.

[Handbook](README.md) · [Next — CI and release](08-ci-release.md)
