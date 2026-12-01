# Cloud Support Lab: Runbooks And Alert Tickets

L1 runbooks and a practice ticket log for alerts and queries, with a sample SLA matrix, escalation steps to a senior engineer, and a shift-handover note. AWS CloudWatch, CloudTrail and IAM notes are documentation only. Sample CloudWatch-style alarm definitions, a generic alert-routing file, and an example IAM policy are included, along with Bash scripts for routine Linux disk, memory and service checks.

This repository does not stand up cloud or container infrastructure. It has no AWS account and no live alert-management system. Rows in the ticket log are labelled `sample-template` and are not closed client tickets. Sample configs use the AWS documentation account ID `123456789012`, RFC 5737 addresses and `example.com` names.

## What's where

| Path | Contents |
| --- | --- |
| [docs/document-alert-or-query.md](docs/document-alert-or-query.md) | How to log and work an alert or a query |
| [docs/sla-tracking.md](docs/sla-tracking.md) | Lab-only sample SLA matrix and how to track targets |
| [docs/escalate-to-senior.md](docs/escalate-to-senior.md) | When and how to escalate to a senior engineer |
| [docs/shift-handover.md](docs/shift-handover.md) | Shift-handover note format |
| [docs/aws-monitoring-and-logging.md](docs/aws-monitoring-and-logging.md) | CloudWatch, CloudTrail and IAM study notes |
| [alerts/](alerts/) | Sample CloudWatch-style alarm JSON and a generic routing file |
| [policies/iam-readonly-monitoring.json](policies/iam-readonly-monitoring.json) | Example read-only IAM policy for those APIs |
| [scripts/](scripts/) | Disk, memory and service checks |
| [templates/](templates/) | Blank ticket, status-update, escalation and handover forms |
| [tickets/ticket-log.csv](tickets/ticket-log.csv) | Practice ticket log. Shipped rows are labelled `sample-template`. |
| [tests/](tests/) | Config and script tests |

## Run the Linux checks

From the repository root. The scripts read the local host only. They do not call AWS or any other network service.

```bash
./scripts/check_disk.sh
./scripts/check_disk.sh --path / --threshold 80

./scripts/check_memory.sh
./scripts/check_memory.sh --threshold 80

# Service name (uses systemd when available, otherwise a process name match)
./scripts/check_service.sh cron

# Or check a pid file / exact process name
./scripts/check_service.sh --pidfile /run/sshd.pid
./scripts/check_service.sh --process sshd
```

Each script prints one tab-separated status line and exits 0 when the check is clean, 1 when it alerts, or 2 on usage errors.

## Validate configs and run tests

From the repository root, with Python 3.10 or newer:

```bash
python3 -m unittest discover -s tests -v
```

Copy a `sample-template` row from the ticket log when you practice the runbooks. Do not commit secrets or real customer tickets.

MIT License.
