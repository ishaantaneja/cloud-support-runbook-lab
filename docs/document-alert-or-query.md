# Procedure: document an alert or a query

Use this procedure for every practice item in [tickets/ticket-log.csv](../tickets/ticket-log.csv). An alert is a signal from a sample alarm or a Linux check. A query is a question from a lab user. Both follow the same record, SLA and update path.

Times and targets in this lab are practice only. They are not a customer or employer SLA.

## 1. Open the record

1. Allocate the next ticket ID (`AL-` for an alert, `Q-` for a query).
2. Add a row to [tickets/ticket-log.csv](../tickets/ticket-log.csv). Leave shipped `sample-template` rows as they are. On a ticket you are actually working, leave `sample_type` blank or use a label of your own. Do not present practice rows as client tickets.
3. Copy [templates/ticket.md](../templates/ticket.md) and fill it as you work.

Capture:

- Type: `alert` or `query`.
- Priority, using [sla-tracking.md](sla-tracking.md).
- Status: `open` when logged, `in-progress` when you start work, `escalated` if you raise it to a senior engineer.
- `open_time` as ISO 8601 with a timezone offset, then `sla_target` as `open_time` plus the resolution target.
- The source (alarm name, check script output, or the lab user's words), the asset (for example `lab-host.example.com` or instance `i-1234567890abcdef0`), and the first symptom.

## 2. Confirm and start work

For an alert:

1. Read the matching sample definition under [alerts/](../alerts/) if there is one.
2. Confirm the symptom with a second check. Use [scripts/check_disk.sh](../scripts/check_disk.sh), [scripts/check_memory.sh](../scripts/check_memory.sh) or [scripts/check_service.sh](../scripts/check_service.sh) when the symptom is disk, memory or a service on the local lab host.
3. If the second check is clean, note that the alert did not repeat and keep watching. Do not raise a high-priority ticket for a single cleared blip unless it happens again.

For a query:

1. Restate the question in the ticket so the next reader can see it without the original message.
2. Answer from the runbooks and the [AWS notes](aws-monitoring-and-logging.md) when you can. If the answer needs a change you are not allowed to make, or a judgment you cannot stand behind, follow [escalate-to-senior.md](escalate-to-senior.md).

Set status to `in-progress` when you start. Do not store passwords, access keys or other secrets in the ticket.

## 3. Keep the record current

Write checks and actions as you go, including the exact commands you ran and the time of each result. Send a short update with [templates/status-update.md](../templates/status-update.md) when you start work, when you need something from the reporter, when the state changes, and when a promised check time is reached.

Update the CSV `status`, `escalation` and `notes` columns at the same time.

## 4. Finish or raise

If first-line steps clear the alert or answer the query, confirm with a follow-up check (for an alert) or with the reporter (for a query). Record what you found. Do not invent a closure or add a closed row you have not worked.

If first-line steps are exhausted, the next action is outside L1, or the SLA target is at risk, follow [escalate-to-senior.md](escalate-to-senior.md).

At the end of a practice shift, copy [templates/shift-handover.md](../templates/shift-handover.md) and follow [shift-handover.md](shift-handover.md) so the next person can pick up open tickets.
