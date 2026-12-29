# Strata contributor instructions

These instructions apply throughout this checkout to Codex, other agents and people working with agents. Follow the owner's current directions and applicable higher-priority instructions. The project records complement any separately authorized work log. Never register this project or post its contents to an external service on your own.

## Start and resume

1. Read [the record protocol](records/README.md). Run `git status -sb`, `python scripts/records.py open` and inspect the tail of [the session log](records/sessions.md). Preserve existing work.
2. Review the available conversation and open requests. Identify unfinished, interrupted, superseded or dependent tasks before choosing the next step. Reconcile against the code, tests and actual release tags. Do not invent missing history.
3. Assign a stable request ID to **each** new request or distinct change. Append a row in [the request ledger](records/requests.md) with the scope, short plan, intended version and acceptance evidence. Reuse an ID for follow-ups to that same scope.
4. Append a start or resume event in the session log with a session ID, actor, affected request IDs and initial plan. Coordinating agents must reconcile delegated work and name the contributor role in log events. Never add co-author trailers to Git messages.

## While working

- Append events for decisions, plan changes, experiments, failed checks, recoveries, deliveries and handoffs. Record user corrections and interruptions promptly. Summarize related routine commands in one event. On an interrupted task, include the last verified state, exact remaining work and safe resume point.
- Treat all tracked records as public. Use summaries, repository-relative links, safe commit IDs and generic roles. Keep private document content, filenames, user identities, account identifiers, raw transcripts, model traces, credentials and machine paths out of Git. Never copy restricted material into a log.
- Append corrections in new rows. Preserve the entire previous file, including its header and ordering. Reconcile parallel changes by retaining the accepted prefix and appending only new events. Never force-rewrite records to resolve a conflict.
- Follow [Contributing](CONTRIBUTING.md) for Git Flow, Conventional Commits, tests and hooks. Include a new session event in each change commit. Keep public screenshots synthetic. Do not publish, spend, change shared services or run live cloud tests without authorization.

## Before handoff

1. Revisit each request in the available conversation. Complete all safe, authorized remaining steps. Append status changes with evidence. Leave external dependencies pending and state exactly what is missing. Record supersession explicitly.
2. If the work changes the product, update [release notes](CHANGELOG.md). Append a [version register](records/versions.md) row for a milestone, tag or publication with its verified revision, request IDs and actual release link when available. Distinguish an unreleased checkpoint from a tag or a hosted release.
3. Append a verification and handoff event. Include test results, incomplete checks, pending approvals and any next action. Include the branch, checkpoint, verification command and next owner or resume action. Use the [revision map](records/revisions.md) to resolve pre-publication IDs. Avoid history edits to insert a commit's own hash. Refer to it in the next event or use the request ID and Git history.
4. Run `python scripts/records.py check`, `python scripts/check_guides.py` and the relevant unit and browser checks. Inspect the staged diff and run the hooks. Report results, decisions and unresolved items to the owner. Keep any required external logging within its own scope and privacy rules.


## Public repository

- Use a fresh topic from the current published history. Local-only branches created before publication have private Git metadata. Never push them, mirror this checkout or use a wildcard push. Use an approved public identity. Inspect the entire outgoing revision range and run a redacted secret scan before publishing.
- Keep all private input folders, evaluation outputs and local hosting configuration out of documentation builds. Only allowlisted public content belongs in the Pages artifact. Run `python scripts/build_site.py` before proposing documentation changes.
