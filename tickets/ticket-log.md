# Practice ticket log

Markdown view of [ticket-log.csv](ticket-log.csv). Rows with `sample_type` set to `sample-template` are format examples only. Assets use `example.com` names, RFC 5737 documentation addresses when an address is needed, the AWS documentation account ID `123456789012`, and the documentation instance ID `i-1234567890abcdef0`. They are not closed client tickets.

Copy a row, give it a new ticket ID, and follow [docs/document-alert-or-query.md](../docs/document-alert-or-query.md), [docs/sla-tracking.md](../docs/sla-tracking.md) and [docs/escalate-to-senior.md](../docs/escalate-to-senior.md) when you log practice work. Use the forms in [templates/](../templates/) for updates, escalations and shift handover.

| ticket_id | sample_type | type | priority | summary | asset | status | open_time | sla_target | escalation | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AL-SAMPLE-01 | sample-template | alert | P1 | Lab sample instance status check failed | i-1234567890abcdef0 | open | 2026-11-28T09:00:00+05:30 | 2026-11-28T13:00:00+05:30 |  | Sample template row. Copy this format for a practice alert. Not a closed client ticket. |
| AL-SAMPLE-02 | sample-template | alert | P2 | Lab sample CPU utilization alarm on documentation instance | i-1234567890abcdef0 | open | 2026-11-30T18:45:00+05:30 | 2026-12-01T02:45:00+05:30 |  | Sample template row. Copy this format for a practice alert. Not a closed client ticket. |
| AL-SAMPLE-03 | sample-template | alert | P3 | Lab sample root disk usage above threshold | lab-host.example.com (192.0.2.10) | open | 2026-11-29T14:10:00+05:30 | 2026-12-01T14:10:00+05:30 |  | Sample template row. Copy this format for a practice alert. Not a closed client ticket. |
| Q-SAMPLE-01 | sample-template | query | P3 | How to read an access-denied event with CloudTrail LookupEvents | account 123456789012 | open | 2026-11-30T10:00:00+05:30 | 2026-12-02T10:00:00+05:30 |  | Sample template row. Copy this format for a practice query. Not a closed client ticket. |
| Q-SAMPLE-02 | sample-template | query | P4 | What does TreatMissingData mean on a CloudWatch alarm | lab-host.example.com | open | 2026-11-27T08:30:00+05:30 | 2026-12-02T08:30:00+05:30 |  | Sample template row. Copy this format for a practice query. Not a closed client ticket. |
