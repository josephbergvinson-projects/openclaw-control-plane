# From a request to a verified result

The control plane is the collection of instructions, configuration, software and host procedures that lets an OpenClaw assistant carry work across sessions. You can adopt the workspace alone, inspect the runtime changes or operate both.

## Follow one request

> Put the latest Alpha and Beta calls on my work calendar.

1. **Resolve the conversation.** The gateway identifies the requester, session and reply destination. A shared thread may call for a different level of detail than a private message.
2. **Load the relevant context.** The assistant consults the workspace for project names and account choices. The calendar service supplies current times and cancellations.
3. **Choose the route for each action.** The two invitations can come from different providers. The destination calendar has its own account and write permission.
4. **Reconcile existing state.** Look up the events by invitation identity before creating anything. A worker can read a source while the parent owns the calendar updates.
5. **Verify and report.** Read back the saved events. Return the times, time zone and any exception to the original conversation. If the second invitation is missing, say which meeting was added.

The [calendar walkthrough](07-worked-example.md) includes retries and a changed invitation.

## Choose a starting point

- To adapt the assistant's decisions, start with [workspace policy](05-policy-and-authority.md) and [project context](08-memory-and-context.md).
- To connect a service, start with the [route registry](11-integrations-and-capability-routing.md) and an account you can verify.
- To investigate a reply lost after a restart, follow the [runtime source map](20-runtime-source-changes.md) and [delivery guide](13-delivery-and-control-surface.md).
- To run the system yourself, use the [adoption guide](17-adoption-guide.md). Each step names an observable result.

[All guides](README.md)
