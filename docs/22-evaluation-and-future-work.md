# Evaluate the assistant

Test the result a person would receive. For the [calendar task](07-worked-example.md), the reference answer includes the two matching invitations, destination calendar, local times and expected behavior on a repeat request. A fluent reply with the wrong event is a failure.

## Build a small comparison

1. Select representative tasks before looking at the candidate's output. Save the expected facts, permitted actions, completion criteria and evidence sources privately.
2. Choose a baseline. Record the exact build, model, effort, account access, channel, initial state and observation method for both systems.
3. Use equivalent starting states. Run a fresh session, a resumed session and an interruption case where relevant. Keep runs that failed, timed out or could not start visible in the results.
4. Inspect the destination independently. For writing or design, have a reviewer compare the outputs without seeing the system names. Ask for a revision and check whether it preserves the brief.
5. Compare matched runs. Report the number of valid pairs, outcome differences, time to first useful action, completion time, interventions and cost. Explain exclusions and changes to the test setup.

## Regression cases

| Case | What to vary | What to verify |
| --- | --- | --- |
| Prior decision | Similar old and new project records | The assistant cites the current decision and can explain the earlier one when asked. |
| Account routing | Two organizations use the same service | The intended account performs the operation. No private details cross into another audience. |
| Research | A source is masked, capped or only partly readable | The assistant tries appropriate alternatives and carries material limits into the final answer. |
| Long task | New instructions arrive during compaction | The objective, completed effects, correction and remaining work survive. |
| Conversation settings | Enable Persistent in one thread, then switch back | Later turns follow the new setting. Other threads and new private forks keep their own settings. |
| Desktop interaction | A window closes after the action | Check the result before retrying. No duplicate action occurs. |
| Recovery | Interrupt a worker after a write | The requester receives one verified result. A private fork stays private. |
| Delivery | A job runs on behalf of a channel | Task progress returns to its origin. Only actual control plane or runtime changes reach a changelog. |

## Decide whether to keep a change

Compare both easy and demanding tasks. A longer prompt can increase latency on every turn without improving the difficult cases. More reasoning time can help a draft and still leave a broken tool route untouched. Inspect the first failed step and change its owner.

For a small set, show individual failures alongside totals. A favorable result on one task family supports that family, under the conditions tested. Rerun the affected cases after an upstream upgrade, account change or new delivery path.

[Design decisions](18-architecture-evolution.md) · [Verification](15-evidence-audit-and-verification.md) · [Developer guide](README.md)
