# Project records

Use these records to resume work, trace a request to a revision or distinguish a plan from a shipped change. The initial backfill summarizes the available conversation and Git history. It does not claim exact times for work that predates the log.

| Record | When to append | Meaning |
| --- | --- | --- |
| [Requests](requests.md) | New scope, changed plan, new evidence, blockage, correction or completion | Last row for an ID gives its current state. Earlier rows preserve the decision trail. |
| [Sessions](sessions.md) | Start, resume, meaningful activity, interruption, commit, verification or handoff | One session can cover several requests. Use separate rows for distinct events. |
| [Versions](versions.md) | Local milestone, tag or hosted publication | Use a known revision. Label work Unreleased until a tag actually exists. |

## Trace a change

The [live status index](https://javaniecampbell.github.io/Strata/activity.html) joins each stable request ID to its latest session and version entry. It is rebuilt from the ledgers, so there is no second status file to maintain. Use the [public revision map](revisions.md) for original local commit references. See the [v1.0.0 tag](https://github.com/javaniecampbell/Strata/tree/v1.0.0) for the original baseline.

A handoff should let another person continue without the original conversation. Record the branch and checkpoint, the decision and rationale, the command or test that verified it, and any open work with an owner and next action. Use the local date and include an ISO time with offset in the outcome for a time-sensitive event. When correcting an earlier decision, name the affected request and session. Preserve the earlier rows.

## Record a change

1. Run `python scripts/records.py open` for unfinished work or `python scripts/records.py status` for the latest row per request. Check the repository and conversation before acting.
2. Choose the next unused CR number and session ID. A correction or reopened task keeps its existing request ID. Use a new session ID for a distinct work period.
3. Append one row using the helper or an editor. The helper supplies the local date and expects the five remaining cells in table order. Use a single line and avoid vertical bars. The following are examples only. Replace the sample IDs and content before use.

```sh
python scripts/records.py requests CR-999 planned Unreleased "Add an example fixture. Verify the expected rows." "Acceptance requires a passing fixture test."
python scripts/records.py sessions S-999 Contributor CR-999 start "Reviewed open work and planned fixture coverage."
python scripts/records.py requests CR-999 done Unreleased "Added the fixture." "See the linked test and successful local run."
python scripts/records.py sessions S-999 Contributor CR-999 handoff "Fixture check passed. No remaining local work."
python scripts/records.py check
```

4. For multiple related requests use a quoted comma-separated field such as `"CR-001, CR-002"`. Keep notes public-safe. Link detailed plans or SOPs instead of copying chat transcripts. Record failures and reversals as separate events.
5. Before committing, stage the records alongside the work. The guard compares the index with HEAD. After introduction, non-merge changes require an appended session entry. The PR check also examines the source commits. The link checker verifies repository targets. These controls do not validate the truth of a claim or replace repository access controls.

## Status and release policy

- **planned** means accepted work has not started. **active** means work is underway. **pending** names an external dependency or unresolved decision. **done** requires evidence.
- **superseded** names the replacement decision or request. **cancelled** records the owner's cancellation. To correct or reopen an item append another row with the same ID and explain why.
- Add a version row with the release or milestone name, state, verified commit, related request IDs and a link to [release notes](../CHANGELOG.md). Check `git tag -n` and `git rev-parse TAG^{commit}` before recording a tag. Add a separate publication event with the hosted link only after publication. A local tag has no hosted release URL.
- Review [agent instructions](../AGENTS.md), [the handbook](../handbook/README.md) and [the release runbook](../handbook/08-ci-release.md) before closing a release. Do not amend earlier rows. The controller of a remote repository must configure required checks and history protections.
