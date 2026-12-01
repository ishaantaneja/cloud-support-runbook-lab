# Procedure: escalate to a senior engineer

Escalate when first-line steps in [document-alert-or-query.md](document-alert-or-query.md) are exhausted, when the next action needs a change you are not allowed to make, when a P1 alert is still open at the 15-minute practice mark, or when the resolution target in [sla-tracking.md](sla-tracking.md) is at risk.

Point the escalation at the lab role `Senior Engineer`. Do not invent a client team or a production on-call roster.

## What to complete first

- The ticket form is up to date: checks, actions, current state, and the last reporter update.
- You have a clear reason for escalation, not only "please fix".
- Passwords, access keys and other secrets are not in the ticket.

## How to escalate

1. Copy [templates/escalation-note.md](../templates/escalation-note.md).
2. Fill in the reason, checks already taken, current state, requested next steps, and who was last informed.
3. Set the ticket status to `escalated`. Write `Senior Engineer` in the `escalation` column of [tickets/ticket-log.csv](../tickets/ticket-log.csv) and add a short note.
4. Tell the reporter that the ticket has been raised, and that they will get another update when the senior engineer picks it up.
5. Stay with the ticket until the senior engineer acknowledges it. Do not close it as part of the escalation, and do not leave an escalated ticket silent.

## After the handover

Send a [status update](../templates/status-update.md) that names the new owner and the next promised check time. If your shift ends before acknowledgement, put the waiting escalation on the [shift-handover note](shift-handover.md) so it is not dropped.
