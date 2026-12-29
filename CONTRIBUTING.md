# Contributing to Strata

Use the same checks for manual work and agent-assisted changes. Keep each commit focused. Never place real project files, traces, local settings, deployment lists or training data in examples, tests or screenshots.

See the [developer guide](handbook/07-development.md) and [CI runbook](handbook/08-ci-release.md) for architecture, matrix validation and PR policy.

## Request and session records

Read [AGENTS.md](AGENTS.md) and [the recording rules](records/README.md) before starting. Record each request and plan, then append a session event alongside each change. Follow up with evidence and remaining work. Use `python scripts/records.py open` to review pending work. Never edit past entries.

## Local setup

Install Git, [git-flow-next](https://github.com/gittower/git-flow-next), [Lefthook](https://lefthook.dev/), Python and Node. From the repository root, run the following once.

```sh
npm ci
npx playwright install chromium
lefthook install
git flow init --preset=classic --main main --develop develop --tag v -d
```

The checked-in `.gitflow` records the shared branch policy. Skip initialization if Git Flow already recognizes this checkout.

## Development

1. Branch from `develop` with `git flow feature start short-name`. Keep `main` for releases.
2. Add coverage for the behavior being changed. Run `python -m unittest discover -v` and `npm test`. The browser test uses a disposable dataset and no Azure key.
3. Stage only intended paths. Review `git diff --cached` and `git diff --cached --check`. Run `python scripts/guard.py` to scan the index and check Python and JavaScript syntax.
4. Use Conventional Commits such as `feat(review): compare selected versions` or `fix(evals): verify citation IDs`. Omit co-author trailers. Lefthook checks the staged tree, commit message and pre-push tests. Preserve these hooks when using automation.
5. Open a pull request into `develop`. Include the behavior change, checks run and known limitations. Release from `develop` through a release branch. Tag the release on `main` and bring any release fixes back to `develop`.

## Public assets and evaluations

Run `npm test -- --screenshots` to refresh the synthetic screenshots. Review each image before staging. The guard permits PNGs in `assets/public/` and cannot identify private information inside an image. It is a backstop for common mistakes, not a complete secret scanner.

Keep local cases in `evals/private/` and results in `evals/runs/`. Production deployments, cloud evaluations, training, releases and external publication are separate operations. No Azure credentials are required in CI.

The standard checks use synthetic fixtures. Set `STRATA_TEST_PDFS=1` in a shell with Poppler on PATH to additionally check alignment for every revision pair in the local `docs/` directory. This optional test runs offline.
