# 08 · CI, PR policy and release runbook

**Owner** — repository administrator or release maintainer. These steps describe configuration on a connected repository. Local Git commits alone cannot enable mandatory remote policies.

## Public repository settings

The [Strata repository](https://github.com/javaniecampbell/Strata) uses a required GitHub Actions gate. The single-maintainer configuration allows a passing PR without a second reviewer. Add independent approval when a second eligible reviewer is available. The Azure file is a portable pipeline definition. It needs an Azure DevOps connection to run. See [documentation publishing](../site/README.md) for the Pages release path.

## What runs

The [GitHub workflow](../.github/workflows/verify.yml) and [Azure pipeline](../azure-pipelines.yml) use three paired configurations. Each row runs independently after the policy job passes.

| Hosted agent | Python | Node.js | Browser |
| --- | --- | --- | --- |
| ubuntu-latest | 3.11 | 22 | Chromium |
| windows-latest | 3.12 | 22 | Chromium |
| macos-15 | 3.13 | 24 | Chromium |

The policy job checks staged or checked-out content, syntax, common sensitive paths, JSON formats and guide links. For a PR, it checks the commit range for Conventional Commit messages, co-author trailers, whitespace and sensitive files, including files added then removed. GitHub additionally validates the PR title from the event payload. Azure checks source commits using the two parents of the validation merge commit. Azure title review remains a reviewer responsibility.

Lefthook runs source and guide checks at pre-commit, message policy at commit-msg and unit and browser checks at pre-push. Run `lefthook install` in every clone. Use the same rules for agent-authored work. A local hook can be skipped by a client, so use server-side branch policies too.

## SOP 08.1 · Enable GitHub checks

1. Confirm that the target repository and visibility are approved. Review the history for private paths, credentials and screenshots before the initial push. Keep secrets out of PR jobs.
2. In the repository's Actions settings, allow the checkout and runtime setup actions used in the workflow. Keep default workflow permissions read-only.
3. Open a small PR targeting develop. Use a title such as `docs: clarify case import`. Fill in the template. Wait for **Repository policy**, all three OS jobs and **Strata merge gate**.
4. In the repository's rulesets or branch protection settings, target main and develop. Require a PR, at least one independent review, resolution of discussions and the **Strata merge gate** status. Require fresh approval on material changes. Limit bypass and force-push permissions.
5. Test with a temporary nonconforming PR title. Confirm the gate fails. Correct the title and verify the edited event triggers another run. Confirm a draft or unapproved change cannot merge under the configured policy.
6. If adopting a merge queue, add and test the corresponding merge-group trigger before requiring the queue. The supplied workflow handles branch pushes, pull requests and manual dispatch.

Reference procedures are in [GitHub's branch protection guide](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and [matrix guide](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations).

## SOP 08.2 · Enable Azure Pipelines

1. In the approved Azure DevOps project, create a pipeline from the existing repository. Choose the existing YAML file at the repository root named azure-pipelines.yml.
2. Grant only the source-read access and hosted agent capacity required for verification. Do not attach a production service connection, Foundry key or deployment secret to PR validation.
3. Queue a development-branch build. Check **Policy**, then the Linux, Windows and macOS jobs. If hosted capacity is restricted, allow queued legs to complete before assessing the outcome.
4. For Azure Repos Git, open the branch policies for develop and main. Add this pipeline under **Build validation** as an automatic, required check. Set the build to expire when the target changes. Configure minimum reviewers and comment resolution. The YAML PR trigger by itself does not configure Azure Repos build validation.
5. For a GitHub-backed pipeline, check the PR trigger and connection settings. Test a real PR merge checkout. The guard fails if the validation checkout lacks the two commit parents or full history.
6. Verify a failing test blocks completion. Restore it, rerun the policy and all three jobs, and confirm the result is attached to the latest PR commit. Record the build link and reviewed revision.

See [Microsoft's PR trigger reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines) and [job matrix reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-job-strategy?view=azure-pipelines).

## SOP 08.3 · Diagnose a failed gate

1. Check the first failing step. If policy failed, matrix jobs can be skipped. Resolve the original failure first.
2. For a local reproduction, install the matching Python and Node versions. Run `python scripts/guard.py`, `python scripts/check_guides.py`, `python -m unittest discover -v` and `npm test`.
3. To reproduce a PR history check, supply full commit IDs to `python scripts/guard.py --pr BASE_SHA HEAD_SHA`. For shallow clones, fetch the needed history first.
4. If policy flags a secret, stop sharing the branch and follow RB-06. If a legitimate fixture is rejected, review its source and format. Do not disable the policy or move private data into a public allowlist.
5. For browser failures, reinstall the pinned Chromium build using `npx playwright install --with-deps chromium` on a supported agent. Verify the fixture files are listed in the sample server.
6. Correct the defect on the topic branch, add a regression test and rerun verification. Store only sanitized evidence in the PR.

## SOP 08.4 · Prepare and release

1. Verify a clean develop branch, passing checks, reviewed dependencies and the intended release scope. Record the previous compatible tag and back up local operator data separately.
2. Start a Git Flow release branch for the approved version. Update the package version, lockfile and changelog together. Document migrations, compatibility and rollback steps.
3. Run the complete matrix. Install a clean checkout and follow the first exercise in the [handbook](README.md). Confirm no private data was required and the four sample editions load.
4. Open the release PR to main. Review the complete history and require the configured checks. Use a Conventional Commit title for any generated merge commit.
5. Follow the [version register procedure](../records/README.md) for each verified revision and hosted release. After approval, merge, record the final main commit and create an annotated tag for that exact revision. Never move an existing published tag. Push or publish only with explicit release authorization.
6. Bring release fixes back into develop. Verify a fresh clone at the new tag. If a regression blocks operation, use the separate-checkout rollback in [RB-05](06-operations.md) and prepare a reviewed hotfix.

[Handbook](README.md) · [Release notes](../CHANGELOG.md)
