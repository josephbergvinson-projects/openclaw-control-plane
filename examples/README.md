# Reading the examples

These are fabricated explanatory records. They are not live receipts or installable
native state. Never insert them into OpenClaw's SQLite database.

- [Outcome cases](outcomes/cases.json) exercise twelve tasks against a local
  destination. [Run a matched comparison](../docs/22-evaluation-and-future-work.md#run-the-twelve-local-cases)
  to check recorded effects and answers.
- [Native run](native-run.example.json) projects the stable `subagents` tool's
  `src/agents/tools/subagents-tool.ts` list/wait observation. It shows execution
  `terminal` with outcome `ok`
  alongside delivery `pending`: finishing work and delivering it are separate facts.
  The accompanying schema checks only this illustrated subset, not every native field.
  Wait with the returned `runIds`; a wait timeout never cancels work or consumes
  completion delivery. The parent still owns its required post-child work and final.
- [Scheduler inventory](scheduler-entry.example.json) describes an operator's
  ownership and acceptance record. The native scheduler's own schema owns execution.
- [Known issue](known-issue.example.json) records a contained limitation, evidence and
  a condition for checking it again.

The workspace package includes the registries and helpers. Reconstruct the runtime contracts, parsers and tests using the [runtime package](../runtime/README.md).
