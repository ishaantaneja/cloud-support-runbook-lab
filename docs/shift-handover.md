# Procedure: write a shift-handover note

Use this at the end of a practice shift so the next person can pick up open alerts and queries. The format is a practice note, not evidence of a live 24/7 rota.

Copy [templates/shift-handover.md](../templates/shift-handover.md). Leave a field as `_` when there is nothing to record. Do not invent closed work to make the shift look quiet.

## What to include

1. Shift start and end, and your name or lab handle.
2. Every ticket still `open`, `in-progress`, `escalated` or `monitoring`, with priority, SLA target, and the current state in one or two lines.
3. Tickets at or near their [SLA target](sla-tracking.md), called out in their own list.
4. Escalations that are still waiting on a [senior engineer](escalate-to-senior.md), including the time they were raised and whether they have been acknowledged.
5. Checks you left running, and the time the next check is due.
6. Queries that still need an answer.
7. Anything the next shift should not miss, such as a repeated alarm or a host that recovered but needs a follow-up check.

## Rules for the note

- Keep secrets out of the handover. Do not paste passwords, access keys or tokens.
- Point to ticket IDs rather than rewriting the whole record.
- If nothing is open, say so clearly and still record the shift window.
- Leave the note where the next person will find it, and update [tickets/ticket-log.csv](../tickets/ticket-log.csv) before you sign off.
