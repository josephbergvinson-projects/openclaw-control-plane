# End-to-end workflows

These fictional cases show how to combine the workspace, agent runtime and host tools. The service names and route identifiers come from the [public registry](../workspace/registry/integration_routes.json). Each case gives a way to tell whether the job succeeded. To try the routing example without a connected account, [inspect the routes locally](#inspect-the-routes-locally).

## Turn private research into a public talk

> Turn my interviews, notes and drafts into a ten-minute talk for product designers. Use my published essays as a voice reference. Give me a source sheet and leave out anything I can’t quote publicly.

Start with the operator’s [writing preferences](../templates/WRITING.example.md) and examples written for a similar audience. Use those pieces to learn the voice. Build the argument from the interviews and project records.

A researcher can check attributions while another worker compares successive drafts. The parent owns the through line and the finished script. Suppose an early draft names a participant, but the original interview record permits anonymous use only. Carry that restriction through the script, notes and any revision. If permission is unclear, use material cleared for the talk.

Keep the source sheet private. Link claims to the original recording or note and mark any interval that could only be checked against an automatic transcript. Time a read-through, check the quotations and make sure a request to shorten the talk preserves the qualifications that matter.

[Operator preferences](05-policy-and-authority.md#where-to-put-an-instruction) · [Source retrieval](08-memory-and-context.md#retrieve-the-record-that-answers-the-question) · [Review a revision](22-evaluation-and-future-work.md#build-a-small-comparison)

## Investigate a regression and verify a preview

> Beta’s export drops the last row on large reports. Fix it, test it on a preview and put the link and your findings on BET-42. Leave production alone.

A single task crosses the issue tracker, source checkout, deployment service and browser. The user’s project stays the same. The login and the action change at each step.

| Step | Route or source | Check |
| --- | --- | --- |
| Recover the report | `linear-company-beta-mcp` | Resolve the workspace, project and issue. Read the latest reproduction steps and any correction from the requester. |
| Reproduce and fix | [Project registry](../workspace/registry/project_topology.json) and the bound source checkout | Build a synthetic case with 101 unique IDs and a page size of 100. Capture the missing ID, fix the pagination and test 99, 100 and 101 rows. |
| Select the preview | `vercel-company-beta-browser` | Verify the active team, project, Preview environment and candidate revision before acting. |
| Verify the result | The exact preview URL and a fresh browser observation | Download the export and compare the IDs against the input. A duplicate can hide an omission in a row count. |
| Deliver | `linear-company-beta-mcp` and the requesting conversation | Reopen the comment on BET-42 and check its preview link. Send the requester the result and a link to the issue. |

The example assumes the installation can edit that checkout, make the candidate available to the preview service and write to the issue. Each needs its own working access. A repository read alone establishes none of those effects.

### Recover a lost response

Suppose the deployment request times out as the agent loses its connection. Meanwhile the requester adds “Include a test with an empty last page.”

1. Recover the original task and the later correction. If a worker was testing the export, inspect its result before launching another one.
2. Check the provider for a deployment with the intended team, project, environment and revision. If it is still building, follow that deployment. If it is ready, verify that URL. Resolve an ambiguous match before issuing another write.
3. Run the extra boundary case. If the fix changes, test the new revision and use its preview for the handoff.
4. Reopen BET-42 to see whether a comment already landed. Leave one current result, preserving any later edits by the team.

The issue should identify the defect, the fix, the tested revision and the preview. Keep logs and intermediate browser observations with the work unless the audience needs them.

[Worker return path](06-execution-and-durable-lanes.md#follow-the-return-path) · [Computer use](20-runtime-source-changes.md#browser-and-desktop) · [Delivery recovery](13-delivery-and-control-surface.md#reconnect-without-duplicating-work)

### Inspect the routes locally

Run this from the repository root or the root of an installed reference workspace. It reads the example declarations from disk. It makes no provider requests.

```sh
python3 -B - <<'PY'
import json
from pathlib import Path

root = Path("workspace") if Path("workspace/registry").is_dir() else Path(".")
registry = json.loads((root / "registry/integration_routes.json").read_text())
for route in registry["routes"]:
    if route["system"] == "vercel":
        print(route["route_id"], *sorted(route["operations"]))
PY
```

```text
vercel-company-alpha-browser project-read team-read
vercel-company-beta-browser preview-delete preview-deploy project-read team-read
```

Both can inspect a project. Only Beta declares a preview deployment. Neither declares a production promotion. For a connected installation, the [resolver](11-integrations-and-capability-routing.md#inspect-a-route) also considers the requested operation, account bindings and available evidence. Verify the active team in the provider before using the selected route.

## Reconcile conflicting business metrics

> Alpha’s dashboard shows 1,240 new workspaces. The weekly brief says 1,198. Find out why and update the brief and its supporting workbook.

First establish the reporting period, time zone and definition. Suppose the [project documentation](../workspace/scripts/company_alpha_docs_mcp_adapter.py) defines the metric as unique customer workspaces. The dashboard counts creation events. The two numbers can both be reproducible.

Use the configured analytics route to examine the query and reproduce its result. Compare the underlying records with the brief’s source. Apply the exclusions in order so the two groups cannot overlap.

| Step | Removed | Remaining |
| --- | ---: | ---: |
| Count creation events for the same period | 0 | 1,240 |
| Deduplicate by workspace ID | 29 repeat events | 1,211 |
| Exclude internal workspaces from that distinct set | 13 workspaces | 1,198 |

The brief already has the right customer count. Add the definition, make the workbook calculation traceable to the source and explain the dashboard’s broader measure. Reopen the updated files and recalculate the total. If a query was capped, identify the unexamined interval and keep the last fully covered checkpoint.

[Working with project records](08-memory-and-context.md#maintain-useful-project-context) · [Analytical workbook](../templates/analytical-workbook.md) · [Source verification](15-evidence-audit-and-verification.md)

## Carry a decision from a meeting into a project

> Capture the launch decision, update the project brief and follow up in the team thread when design signs off.

During an authorized voice session, identify the speaker, room and intended audience. If the group moves rooms, finish the old recording under its original session. Reconcile transcript coverage before attributing a decision. Keep a proposal separate from an agreed change.

Suppose the team approved the launch copy but deferred the date. Update the brief in place, preserve the earlier rationale and link to the decision where the reader has access. Give the scheduled follow-up the project, source of design approval, original thread and stopping condition. On resumption, read the current approval and check whether the thread already contains the result.

In a fresh session, ask “What is still blocking launch?” The answer should distinguish approved copy, pending design sign-off and an undecided date. A listener who cannot access the private recording should still get an appropriate project update.

[Voice capture](20-runtime-source-changes.md#voice-and-delivery) · [Scheduled continuation](12-scheduling-and-background-work.md) · [Fresh sessions](08-memory-and-context.md#what-enters-a-session)

## Diagnose a release that looks healthy

> The agent finished the work, but the app still shows it as active. Find out whether something is running.

Compare the session list with the parent run and its descendants. A waiting child can still need a result. A completed child whose delivery was discarded during restart recovery can retain an old pause record. The two cases should produce different activity states.

Trace the calculation through [the gateway and worker registry](20-runtime-source-changes.md#context-accounts-and-sources). Test both cases, including a still-running grandchild. If a fix already passed in source, compare the code under test with the release serving the affected client. Check a completed task and an active task side by side before treating the issue as resolved.

[Serving release](10-runtime-releases-and-promotion.md) · [Health checks](14-guards-health-and-restoration.md) · [Evaluation](22-evaluation-and-future-work.md)
