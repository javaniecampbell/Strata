# Strata handbook

Start with the task you need to finish. All procedures refer to the current checkout. Screenshots show the bundled fictional Release handbook or disposable test data. They contain no production evaluation results.

| Reader | Start here | Outcome |
| --- | --- | --- |
| First-time operator | [01 · Install and commission](01-setup.md) | A clean installation with a working sample and optional Azure connection |
| Document owner or reviewer | [02 · Review documents](02-review.md) | A repeatable comparison with source references and handoff notes |
| Evaluation author | [03 · Build a case suite](03-cases.md) | A validated local suite entered manually, pasted or uploaded |
| Evaluation lead | [04 · Run and interpret evaluations](04-evaluations.md) | A reviewed configuration and optional approved JSONL export |
| Third-party implementer | [05 · Integration and acceptance](05-integration.md) | A supported data exchange, contract test and handover checklist |
| Support or operations | [06 · Operations runbooks](06-operations.md) | Health checks, diagnosis, backup, restoration and rollback |
| Developer | [07 · Development guide](07-development.md) | A working branch, tested change and regenerated screenshots |
| Repository administrator | [08 · CI and release](08-ci-release.md) | Two validation pipelines, branch policies and a release procedure |

## First complete exercise

1. Install the app, launch it and open **Release handbook**. Leave Azure unset.
2. Compare v3.0 with v4.0. Find the monitoring change and confirm both source lines.
3. Select all four versions. Switch to Converged and trace the reviewer requirement.
4. Open Evaluations → Case library. Add the single case from guide 03, then paste two more cases and upload the template.
5. Open New run and choose the five-case suite. Verify the question text and count. Stop here for a no-cost exercise.
6. If authorized to use Azure, run the suite and inspect each failed result. Submit an approval only after independent review. Test cases must stay held out.
7. Use the handoff checklist in guide 05 and the backup procedure in guide 06.

**Scope.** Strata is a single-user, loopback application. The case library stores files locally. A cloud review or benchmark transmits the selected evidence. A public fork needs only the repository and synthetic examples. Do not transfer the operator's working directory.

[Request and session records](../records/README.md) · [Project overview](../README.md) · [Release notes](../CHANGELOG.md) · [Contribution policy](../CONTRIBUTING.md)
