# Copy two invitations into one calendar

> Add tomorrow's Alpha and Beta calls to my work calendar.

The example uses fictional accounts and a destination called **Work**. It illustrates the decisions around a calendar operation. The [Apple Calendar helpers](../workspace/scripts/apple_calendar_common.py) require a configured Mac and calendar access.

## Resolve the sources

Resolve “tomorrow” in the operator's time zone. Read the current invitation and its updates from each company account. Use the invitation identifier and recurrence instance when available. A calendar can contain several events with the same title.

| Record | Current invitation | Destination before the request |
| --- | --- | --- |
| Alpha · A17 | 09:00–09:30, Europe/London, revised joining link | An existing entry still has the old link |
| Beta · B42 | 13:00–14:00, Europe/London | A chat mentions 12:30. No matching event exists. |

The agent may read the two sources independently. The parent owns both updates and the final reply. A worker that sees an invitation must know whether its task ends at returning the details.

## Reconcile the destination

1. Look up both records on **Work**. Check the date, recurrence, organizer and joining details before matching an entry by title alone.
2. Update Alpha in place through a route that supports edits. Preserve the event identity and unrelated local notes.
3. Create Beta with the time zone, joining URL and relevant notes from the current invitation. Copying a call into a private calendar does not require sending new invitations.
4. Reopen both events by their destination IDs. Compare start, end, time zone, link and calendar. Search the same interval for duplicates.

## Recover a timeout

Suppose the create call returns no receipt. Query **Work** again. If Beta exists and its fields agree, retain that event and finish verification. If the result remains ambiguous, report the uncertainty and preserve the evidence needed to resume. Repeating the create blindly can produce duplicates.

## Report what changed

> I updated Alpha's joining link and added Beta to Work. Both calls are confirmed for tomorrow at 09:00 and 13:00 London time.

An identical second request should find both entries and make zero changes. If the Beta invitation was inaccessible, the answer should instead say what happened to Alpha and which Beta detail remains unresolved.

[Routing](11-integrations-and-capability-routing.md) · [Verification](15-evidence-audit-and-verification.md)
