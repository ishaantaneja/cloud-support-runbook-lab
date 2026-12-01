# Procedure: track tickets against sample SLA targets

These targets are for the practice ticket log only. They are not a customer or employer SLA, and they are not measured service levels. They also appear as practice timings in [alerts/alert-routing.yml](../alerts/alert-routing.yml).

## Sample SLA matrix (lab only)

Clock both targets from `open_time` in [tickets/ticket-log.csv](../tickets/ticket-log.csv). Use calendar time so timestamps can be compared directly.

| Priority | When to use | Response target | Resolution target |
| --- | --- | --- | --- |
| P1 | A lab host or required service is down, or an instance status check stays failed after a second look. | 15 minutes | 4 hours |
| P2 | A major alert is still firing (for example sustained high CPU or memory) and work is limited, but the host is still up. | 1 hour | 8 hours |
| P3 | A limited alert, or a standard query that can wait a few hours. | 4 hours | 2 calendar days |
| P4 | A non-urgent query or a documentation request. | 1 calendar day | 5 calendar days |

## How to set and track the target

1. Classify the ticket as an alert or a query, then pick a priority from the matrix above.
2. Set `sla_target` on the row to `open_time` plus the resolution target, as ISO 8601 with the same timezone offset.
3. Work toward the response target first: acknowledge, start checks or research, and send a status update.
4. Re-check ageing while the ticket is open. If the resolution target is at risk and first-line steps are not enough, follow [escalate-to-senior.md](escalate-to-senior.md) rather than letting the ticket go quiet.
5. At shift change, list tickets that are inside or past their target on the [shift-handover note](shift-handover.md).
