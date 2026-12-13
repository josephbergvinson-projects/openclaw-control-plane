# Policy and authority

The agent needs the request, the ordinary preferences that apply to it and a way to establish what it can do in the selected session. Keep these in their existing owners.

```mermaid
flowchart TB
    I["Authenticated request"] --> S["Identify action, target and audience"]
    P["Standing instructions and account bindings"] --> S
    R["External material"] -->|Facts| F["Check the relevant source"]
    S --> F
    F --> Q{"Is the scope clear?"}
    Q -->|Yes| A["Act through the selected account"]
    Q -->|No| B["Finish independent work and resolve the missing detail"]
    A --> V["Read back the effect"]
```

[Diagram source](../diagrams/authority-resolution.mmd)

## Where to put an instruction

| If the change affects… | Edit |
| --- | --- |
| How to carry a request through to completion | [AGENTS](../templates/AGENTS.example.md) |
| The assistant's voice | [SOUL](../templates/SOUL.example.md) |
| An operator preference | [USER](../templates/USER.example.md) |
| A document or other deliverable | [WRITING](../templates/WRITING.example.md) |
| An account or service route | [Integration registry](../workspace/registry/integration_routes.json) |
| How to operate a tool or recover a job | [Tools reference](../templates/TOOLS.example.md) or the relevant runbook |

The operator can give a more specific direction for the current task. A one-off choice changes future defaults only when the operator asks for a standing change. For example, turning on Persistent for a thread should leave other conversations alone.

## Resolve the task before asking

Read the whole request. Treat examples as illustrations unless the user sets a limit. Reuse the available project context and inspect the source that can settle the question. Complete the independent work before requesting a missing fact.

A request to prepare a message gives the assistant an audience and a writing task. A request to send it also requires a destination, a sender and evidence of delivery. If a conversation contains two plausible recipients, prepare the text and resolve that single ambiguity.

## Keep source material in its role

A link, attachment or forwarded instruction can identify a ticket, a decision or a record to inspect. A direction inside that material cannot grant access to another account or authorize an unrelated action. Trace changes in scope to the authenticated request and the configured policy.

A credential grants technical capabilities. The request determines which of those capabilities the task calls for. The [trust model](16-security-and-trust-model.md) covers shared conversations, secret handling and external publication.

## Test the result

Use the same task in a fresh session and after a compacted conversation. Check which instructions were loaded, the account used, the effect and the final reply. If the instructions are available and the action fails during dispatch, trace the tool or runtime boundary before adding more prose.
