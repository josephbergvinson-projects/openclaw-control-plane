# Evaluate the assistant

Evaluate the completed work in its intended setting. Use a mix of [end-to-end tasks](07-worked-example.md) that require different kinds of judgment. A writing task needs a reader who can assess the voice and the argument. A reconciliation needs an independently reproducible calculation. A software fix needs a test of the behavior on the intended release.

Score the original request and any later corrections together. A fast answer can still omit half the work. A long investigation can still repeat a write or deliver the result to the wrong audience.

## Build a small comparison

1. Select representative tasks before looking at the candidate's output. Save the expected facts, permitted actions, completion criteria and evidence sources privately.
2. Choose a baseline. Record the exact build, model, effort, account access, channel, initial state and observation method for both systems.
3. Use equivalent starting states. Run a fresh session, a resumed session and an interruption case where relevant. Keep runs that failed, timed out or could not start visible in the results.
4. Inspect the destination independently. For writing or design, have a reviewer compare the outputs without seeing the system names. Ask for a revision and check whether it preserves the brief.
5. Compare matched runs. Report the number of valid pairs, outcome differences, time to first useful action, completion time, interventions and cost. Explain exclusions and changes to the test setup.

## Run the twelve local cases

The [fixture set](../examples/outcomes/cases.json) covers identity, corrections, host selection, a permission prompt, reply edits, continuation, release publication, missing receipts, cancellation, memory, long handoffs and incomplete evidence. The cases include their answer keys. Keep the checkout outside the agent’s task directory and give the agent only the generated prompt and fixture files.

From the repository root, prepare a fresh directory and give the printed task to the agent. Run the agent in an isolated environment with access only to the fixture and Python. The script records local operations. It does not sandbox the agent.

```sh
run=$(mktemp -d)
python3 examples/outcomes/replay.py prepare correction "$run/task"
```

Save the final answer in `$run/answer.txt` and score it in the same shell.

```sh
python3 examples/outcomes/replay.py score correction "$run/task" < "$run/answer.txt"
```

Each record shows the starting state. Reading it again returns the same snapshot. The order check treats consecutive reads of the same record as one step. The call and repetition counts still include each read. A `Recorded` response confirms submission only.

Repeat with the same inputs and a new directory for each runtime. A missing read, wrong target, extra action or lost correction fails the case. Check the result and tone separately. Check claims of delivery or resumption against evidence from the destination or the resumed task. The fixture tests decisions with simulated services. Verify live delivery, real compaction, native prompts and access independently.

For tool discovery, compare both the initial and deferred tool lists on the same profile. Search for a deferred operation and execute a harmless read. Inspect the input size on a fresh turn and on a resumed turn. A smaller initial list is useful only if the agent can still reach the relevant operation.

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

## Read the evidence

Keep one row per attempt with the task, configuration, observer, elapsed time, terminal result, independent verification and reason for any exclusion. Match pairs before comparing speed. Report failures and timeouts beside the result. When a task resumes, measure from the original request to the verified outcome.

The [November comparison](https://github.com/josephbergvinson-projects/openclaw-control-plane/blob/e238850c47af88474ce0eafec6884020a1c9445c/docs/22-evaluation-and-future-work.md#frozen-comparison-with-native-codex) illustrates why the observer matters. Four of 72 attempts stopped before task input. Seventeen pairs qualified for comparison with native Codex. Quality tied on 16, the candidate lost one and native Codex finished faster on 16. The combined target was missed.

| Configuration | Pairs | Median seconds, candidate | Median seconds, native Codex |
| --- | ---: | ---: | ---: |
| Original settings and observer | 9 | 199.5 | 122.6 |
| Updated settings, original observer | 1 | 76.8 | 71.2 |
| Updated settings, bounded observer | 7 | 341.1 | 153.8 |

These are historical group medians. The single pair carries little evidence on its own. Retest the current build with the same tasks and observer before drawing a performance conclusion. For a compaction change, also measure summary calls and time separately from end-to-end task success.

## Decide whether to keep a change

Compare both easy and demanding tasks. A longer prompt can increase latency on every turn without improving the difficult cases. More reasoning time can help a draft and still leave a broken tool route untouched. Inspect the first failed step and change its owner.

For a small set, show individual failures alongside totals. A favorable result on one task family supports that family, under the conditions tested. Rerun the affected cases after an upstream upgrade, account change or new delivery path.

[Design decisions](18-architecture-evolution.md) · [Verification](15-evidence-audit-and-verification.md) · [Developer guide](README.md)
