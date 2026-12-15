# Verify a change

Start with the outcome the requester cares about. In the [export investigation](07-worked-example.md#investigate-a-regression-and-verify-a-preview), a passing unit test covers the pagination fix. An export from the intended preview checks the deployed behavior. Opening the updated issue checks that the team received the right link. Each observation answers a different question.

## Choose evidence for the claim

| Claim | Evidence |
| --- | --- |
| The source is reproducible | Reconstruct from the pinned upstream commit and compare the staged Git tree with the selected manifest. |
| The build works | Record the tool versions, build result and tests of the packaged output. |
| The release is active | Compare selectors, loaded service definitions, running processes and build identity. Check readiness and an ordinary request. |
| Account routing works | Read the active identity, tenant and exact resource. For a write, verify the resulting object and any cleanup. |
| Memory helped | Record the retrieved source, version and whether the answer used it accurately. Repeat in a fresh session. |
| A job works unattended | Inspect the actual trigger, execution, domain result and destination. A manually forced run only exercises part of this path. |
| Interruption is recoverable | Interrupt after an effect, resume, and prove the effect happened once. Check the final reply and cancellation separately. |
| A backup is usable | Restore the selected data to an isolated destination and compare its contents and required metadata. |

## Trace a run

Follow one request ID from receipt to delivery. Record the account, session, release, observation time and scope privately. Retain enough evidence to tell an empty result from a failed or capped search. Keep synthetic examples in shared documentation.

For slow tasks, separate queue time, model time, tool latency, retries, recovery and delivery. Compare time to the first useful action with time to a verified result. A quick acknowledgement can hide a stalled worker.

When a retry succeeds, keep the original failure and explain what changed. Use an independent source for consequential claims, such as the destination record after a write. A second reading of the same cached response adds little.

## Review the repository

Follow [Contributing](../CONTRIBUTING.md) for structural checks and workspace fixtures. Rehearse [reconstruction](../runtime/README.md) from a clean checkout and [installation](17-adoption-guide.md) in an empty destination. Open the installed guide, follow its links and render its diagrams. Inspect public commit metadata, examples and generated outputs before publication.

[Capability evidence](03-capability-provenance.md) · [Evaluation](22-evaluation-and-future-work.md)
