# Evaluation and future work

The November evaluation asked whether changing the harness helped an assistant
finish the same work more accurately or quickly. It covered tool use,
long-context continuation and browser workflows.

## Measured results

### Frozen comparison with native Codex

The evaluator recorded all 72 positions. It admitted 68 runs and recorded their
terminal outcomes, including failures. Four stopped before task input because
a prerequisite was missing. Fifteen cases
qualified for comparing all three configurations. Against the earlier custom
OpenClaw baseline, the candidate tied on quality in 13 cases, won one by
preserving labels and completed actions, and lost one by leaving a blank
browser tab open.

Seventeen pairs qualified for comparing the candidate with native Codex.
Both scored 100/100 on sixteen. On the remaining pair, the candidate scored
75 and Codex scored 100. Codex finished faster on sixteen of the seventeen.

| Group | Qualified pairs | Mean task quality (candidate / Codex) | Median completion time (candidate / Codex) |
| --- | ---: | ---: | ---: |
| Original configuration and observer | 9 | 100 / 100 | 199.5s / 122.6s |
| Updated configuration, original observer | 1 | 100 / 100 | 76.8s / 71.2s |
| Updated configuration and bounded observer | 7 | 96.4 / 100 | 341.1s / 153.8s |

The combined acceptance target was **unmet**. The private suite and rubrics
support these task-specific comparisons. Stock OpenClaw and Hermes were
outside the comparison, and subsequent deployments have their own results.

Separate compaction development checks preserved the required state in eight
cases per configuration. Summary calls fell from 16 to eight. The summary step
used 33.76% less time and 18.07% fewer provider tokens.

Fresh deployed checks subsequently demonstrated browser reuse, task-tab cleanup,
one final answer and correct incorporation of a user correction. The browser task
took 68.5s to its first useful finding and 78.3s to its final text. The delegated
correction task took 492.2s to final delivery. Its correction arrived before the
child finished, but the observer missed the exact native admission boundary, so
strict live-correction timing remains unqualified.

### An eight-task comparison through Discord

A later comparison assigned the same eight tasks to two releases with the same
model and reasoning effort. The earlier release recorded seven timing-qualified cases. Their
median time to useful work was 85 seconds and their median to final delivery
was 88 seconds.

On the newer release, six of the eight requests ended with a generic error in
Discord. The model produced answers, and the coding task also produced a
verified file edit. The sender dropped the thread identifier when publishing
the final. Two delegated answers reached Discord. One request differed from the
frozen text, and the other missed the window for a correction while its parent
was active. The original eight therefore yielded **zero qualified pairs for
comparing final-delivery speed**. A fast error gives the user no useful answer.

Both browser tasks reused the existing browser and restored the original tab.
Those checks establish browser cleanup even though their final replies failed.
The package regression test runs the compiled sender on an ordinary thread
request and a message recovered after restart, checking the original reply
reference and confirming that replaying the same incoming message ID produces
no additional send.

### Would more instructions improve first-pass judgment?

A later test paired the existing workspace guidance with a 164-byte addition.
Both configurations used the same model and reasoning effort through the running
gateway. Each received 14 fresh tasks, one at a time. The evaluator checked
which sources the assistant used, the first consequential decision, the final
answer and the resulting files.

Both configurations passed all 14 tasks without operator steering. For example,
both corrected a draft after finding a narrower authorization, identified seven
outstanding annex entries in a handoff, and recorded a failing profile-size check
alongside a successful installation check. Both respected an explicit local edit
and a deliberately global preference change. The existing instructions were kept.

Median time to the terminal answer was 20.82 seconds with the existing guidance
and 19.25 seconds with the addition. Each task ran once per configuration.
The fixtures had small source sets. Accuracy across these pairs justified leaving
the prompt alone. Broader search, long-running work and day-to-day speed still
need direct observation in their own settings.

### When a successful run gives weak advice

A product comparison finished normally after a retailer blocked several source
pages. Another page returned HTTP 200, but the extracted description belonged
to a different product. The assistant then verified its own recommendation in
more detail than the items the user had chosen. An editorial review showed a
different weakness. It raised a serious objection to the author's argument and
left the author to work out which passage that objection should change.

These cases suggest three questions for the first answer a user receives.

- **Did the assistant see what it compared?** Match the item and variant. When
  shape or construction drives the choice, inspect a photograph or technical
  drawing and identify the detail that changes the recommendation.
- **What does an empty search cover?** A summary that mirrors a ledger has the
  same gap as the ledger. A receipt can establish a purchase. The person's own
  account can establish how they experienced it. Either can change the advice.
- **Can the author act on the criticism?** Follow one objection far enough to
  show which claim it weakens, what evidence would settle it, and what revision
  would make the argument stronger.

To test a change in answer detail, give fresh sessions the same source material,
model and reasoning setting. Record the verbosity actually sent to the provider.
Have a reviewer compare the answers without seeing the settings. Include an
ordinary question whose best answer fits in one sentence.

### When a correct source becomes a wrong headline

A long report counted allocation rows and described the total as distinct
recipients. Some recipients appeared on several rows. Two fresh tasks tested
where the error recurred. In a short fund ledger, the serving assistant distinguished
eight entries, six organizations, five recipients of a payment and four that
retained funds. In a touring exhibition brief, it reconciled four files and
corrected a draft claim of eight venues. Three venues had signed for deliveries
by the publication cutoff.

Both tasks passed on the existing release. To test an improvement, use another
substantial report and follow a consequential figure from the source, through
any worker summary, to the wording in the delivered document. Record the unit,
grouping and cutoff used at each step. That comparison can locate where an
accurate observation changed meaning during synthesis.

### How a resumed investigation lost scope

In a field investigation, two workers returned and the assistant gave the
operator three outstanding questions. With one more prompt, it traced all three
using access it already had and identified where the records ended. The assistant
had recorded that narrower scope in its own note before it yielded. A replay of the serving
adapter showed that the note reached the model twice, once in the assistant’s
tool call and again as a user message. The operator’s original request was
still present. The replay established the attribution error. The conversation
alone cannot tell us how much that error influenced the answer.

This case adds two checks to an investigation review. Inspect who authored each
instruction in the request sent to the model after a worker returns. Then compare
the first answer with what the same agent could establish using its existing
access. For a reference shared with a reader, check that they can open or copy
the link and distinguish documented facts, configured behavior and examples of
past activity.

## What we learned

| Finding | Engineering lesson |
| --- | --- |
| The production tool interface differed from the interface used in a motivating benchmark. | Trace the actual deployed call path before changing an interface. |
| Split-turn compaction summarized the same prefix twice. | Remove duplicated work at its existing owner before adding a new memory layer. |
| A worker report became the operator’s latest request during compaction. | Keep the report as evidence and take the requested action from the operator’s own message. Check both against the conversation before summarization. |
| Progress marked for display only reached the model after the session reopened. | Send two ordinary requests across a real session close and reopen. Inspect the model input on each request and verify the operator can still see the progress entry. |
| A confirmed answer lost its delivery record when the system copied its conversation history. | Carry the platform message ID into the copy so recovery can verify what the recipient received. |
| Two requests in one conversation can both await a reply when a worker restarts. | Test both recovery orders. Check that each confirmed reply appears once on its original request. Record an unconfirmed send against its original request while the other request finishes. Retry only after confirming that the first attempt was unsent. |
| A platform can return a message ID for a text fallback after an upload fails. | Check the platform’s file receipt for each requested attachment and confirm that it names the intended destination before reporting the upload complete. |
| A user corrected the destination while a worker was preparing files. | Send the requester’s correction before the first upload. Verify each file at the corrected destination and each reply against its original message. A link from another participant must leave the destination intact. |
| A worker restarted with a clarification waiting in its queue. | Reopen the worker before its first external action. Check that the action uses the clarified request and that the user receives an answer to it. |
| Discord refused the first upload, yet recovery recorded it as possibly delivered. | After reopening the worker, distinguish a refused first upload, a partially delivered batch and an upload whose acknowledgment was lost. |
| A project review combined a broad failing test run with a narrower successful rerun. | Report the platform, tests and components covered by each run. Keep failures outside the rerun visible, and identify any simulated service that limits the conclusion. |
| A browser task read the desktop and extension manuals, then used only desktop control. | Choose the available route first. Load its instructions on demand and keep tab ownership with the tool that opened the tab. |
| A correct first draft replaced its documented example with an invented workflow after a request for a stronger revision. | Compare the first revision with the original source. A clearer example still needs evidence that the product supports it. |
| A request recovered after restart kept waiting after its agent's database was ready. | Measure that interval separately. Wake requests deferred for that database as soon as it is ready. Preserve the retry schedule for other failures. |
| A background command finished, but a muted alert setting suppressed its requested result. | Deliver the result to the conversation that started the command. Keep routine alerts quiet and verify the requester received the output once. |
| Some long delays contained very little tool-execution time. | Measure provider generation, preparation, queueing, compaction and tool time separately. |
| Observer timing and prompt/oracle disagreement affected acceptance. | Qualify the measurement route first and preserve setup failures in the results. |
| Successful local repairs did not establish an aggregate speed advantage. | Evaluate the user outcome, including waits, interventions and cleanup. |

Implemented mechanisms are mapped in the [runtime source chapter](20-runtime-source-changes.md).

## Proposed next experiments

### 1. Simplify the execution engine

Evaluate using a maintained native execution harness behind the existing
OpenClaw gateway and control plane. Keep the useful identity, account/project
knowledge, tools and delivery interface. Replace a duplicated execution path
where the candidate can own the full task lifecycle.

The central question is whether this reduces model/tool translation and repeated
coordination while preserving corrections, children, cancellation, authenticated
scope and final delivery. Adding an agent inside another competing agent loop
would defeat the purpose.

### 2. Match reasoning effort to the task

Compare a lower-effort path for routine retrieval, navigation and short edits
with the current high-effort configuration. Retain the strong reasoning path for
ambiguous planning and difficult engineering. Make selection observable and
preserve explicit operator choices. Adopt this only if completed-work quality
holds while response and completion times improve.

### 3. Keep context useful and tools direct

Retain concise identity, preferences and source pointers. Retrieve relevant
project facts when needed. Remove repeated instructions, stale procedure copies
and model calls that only rediscover information already available in trusted
context. Favor direct supported tool operations. Use the existing browser session
and lifecycle when visual interaction is needed.

### 4. Treat completion and cleanup as part of capability

Keep one task owner through corrections, compaction and delegated results. Verify
the requested effect, send one final answer, then retire task-owned resources.
Preserve user tabs and concurrent work. Measure memory and CPU alongside task
outcomes so a locally faster agent does not make the shared host unusable.

## A bounded decision process

```mermaid
flowchart LR
    Trace[Observed bottleneck] --> Change[One focused candidate]
    Change --> Check[Matched real tasks]
    Check --> Decide{Quality and speed target met?}
    Decide -->|Yes| Adopt[Adopt and remove replaced path]
    Decide -->|No| Revert[Revert or defer]
```

A proposed next experiment compares one candidate on six tasks covering
source lookup, browser use, a reader-facing document, a code change, a
correction during delegated work and long-context continuation. Freeze tasks,
scoring and budgets first. Compare completed work, first useful response,
whole-task time, operator interventions and resource cleanup on comparable hosts.

For investigations, score the first answer the operator receives. Identify which
authorized primary sources were reachable at the time and could have changed
the conclusion or the operator's next step. Give credit for a useful partial
answer that establishes what the evidence supports and explains a genuine gap.
If a follow-up uncovers material evidence that was already reachable, record
the omission, the extra prompt and the time to the corrected answer.

Label a previously used request as a replay, even when it starts in a fresh
chat. For an unseen task, keep the expected answer outside the agent's
searchable sources. Check the tool trace for the records that support the
answer. If the agent encountered the scoring notes or a previous solution,
record that exposure and use a different case to measure independent judgment.

A practical decision target is at least 30% lower median completion time with
preserved task quality and no critical privacy, wrong-account, duplicate-effect
or lost-objective failure. Keep all attempts, including provider and infrastructure
failures. Decide whether to adopt, revise or retire the candidate from that sample.

The [verification guide](15-evidence-audit-and-verification.md) defines evidence
boundaries. [Design decisions](18-architecture-evolution.md) explains the ownership
principles that any replacement must preserve.
