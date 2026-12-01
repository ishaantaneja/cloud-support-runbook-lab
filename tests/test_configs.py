"""Validate shipped alert definitions, the IAM policy, tickets and documents."""

from __future__ import annotations

import csv
import json
import re
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EM_DASH = "\u2014"
EN_DASH = "\u2013"

ALARM_DIR = ROOT / "alerts"
POLICY_PATH = ROOT / "policies" / "iam-readonly-monitoring.json"
TICKET_CSV = ROOT / "tickets" / "ticket-log.csv"

REQUIRED_TICKET_FIELDS = [
    "ticket_id",
    "sample_type",
    "type",
    "priority",
    "summary",
    "asset",
    "status",
    "open_time",
    "sla_target",
    "escalation",
    "notes",
]

COMPARISON_OPERATORS = {
    "GreaterThanOrEqualToThreshold",
    "GreaterThanThreshold",
    "LessThanThreshold",
    "LessThanOrEqualToThreshold",
    "GreaterThanUpperThreshold",
    "LessThanLowerThreshold",
    "LessThanLowerOrGreaterThanUpperThreshold",
}

TREAT_MISSING_DATA = {"breaching", "notBreaching", "ignore", "missing"}
STATISTICS = {"SampleCount", "Average", "Sum", "Minimum", "Maximum"}
ALLOWED_ALARM_PERIODS = {10, 30, 60, 300, 900, 3600}

SLA_RESOLUTION = {
    "P1": timedelta(hours=4),
    "P2": timedelta(hours=8),
    "P3": timedelta(days=2),
    "P4": timedelta(days=5),
}

DOC_ACCOUNT = "123456789012"
DOC_INSTANCE = "i-1234567890abcdef0"
RFC5737_PREFIXES = ("192.0.2.", "198.51.100.", "203.0.113.")

ALARM_FILES = {
    "cpu-utilization-alarm.json": {
        "AlarmName": "lab-ec2-cpu-high",
        "Namespace": "AWS/EC2",
        "MetricName": "CPUUtilization",
        "Threshold": 80.0,
        "Period": 300,
    },
    "memory-used-alarm.json": {
        "AlarmName": "lab-host-memory-high",
        "Namespace": "CWAgent",
        "MetricName": "mem_used_percent",
        "Threshold": 85.0,
        "Period": 300,
    },
    "disk-used-alarm.json": {
        "AlarmName": "lab-host-disk-root-high",
        "Namespace": "CWAgent",
        "MetricName": "disk_used_percent",
        "Threshold": 85.0,
        "Period": 300,
    },
    "instance-status-check-alarm.json": {
        "AlarmName": "lab-ec2-status-check-failed",
        "Namespace": "AWS/EC2",
        "MetricName": "StatusCheckFailed",
        "Threshold": 1.0,
        "Period": 60,
    },
}

READ_ACTION_PREFIXES = (
    "cloudwatch:Describe",
    "cloudwatch:Get",
    "cloudwatch:List",
    "logs:Describe",
    "logs:Get",
    "logs:Filter",
    "cloudtrail:Describe",
    "cloudtrail:Get",
    "cloudtrail:Lookup",
    "iam:Get",
    "iam:List",
    "iam:Simulate",
)


def repo_text_files() -> list[Path]:
    skip_dirs = {".git", "__pycache__", "output", ".venv", "venv", ".pytest_cache"}
    skip_suffixes = {".pyc", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() in skip_suffixes:
            continue
        files.append(path)
    return files


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value)


class AlarmAndPolicyTests(unittest.TestCase):
    def test_alarm_json_is_valid_put_metric_alarm_shape(self) -> None:
        for filename, expected in ALARM_FILES.items():
            path = ALARM_DIR / filename
            with self.subTest(filename=filename):
                self.assertTrue(path.is_file(), filename)
                alarm = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(alarm["AlarmName"], expected["AlarmName"])
                self.assertEqual(alarm["Namespace"], expected["Namespace"])
                self.assertEqual(alarm["MetricName"], expected["MetricName"])
                self.assertEqual(alarm["Threshold"], expected["Threshold"])
                self.assertEqual(alarm["Period"], expected["Period"])
                self.assertIn(alarm["ComparisonOperator"], COMPARISON_OPERATORS)
                self.assertIn(alarm["Statistic"], STATISTICS)
                self.assertIn(alarm["TreatMissingData"], TREAT_MISSING_DATA)
                self.assertIn(alarm["Period"], ALLOWED_ALARM_PERIODS)
                self.assertIsInstance(alarm["EvaluationPeriods"], int)
                self.assertGreaterEqual(alarm["EvaluationPeriods"], 1)
                self.assertLessEqual(alarm["DatapointsToAlarm"], alarm["EvaluationPeriods"])
                self.assertFalse(alarm["ActionsEnabled"])
                self.assertEqual(alarm["OKActions"], [])
                self.assertEqual(alarm["AlarmActions"], [])
                self.assertEqual(alarm["InsufficientDataActions"], [])
                self.assertIn("Lab sample only", alarm["AlarmDescription"])
                self.assertIn("Not attached to a live AWS account", alarm["AlarmDescription"])
                self.assertIn(DOC_ACCOUNT, alarm["AlarmDescription"])
                self.assertIn(DOC_INSTANCE, alarm["AlarmDescription"])
                dimensions = {item["Name"]: item["Value"] for item in alarm["Dimensions"]}
                self.assertEqual(dimensions["InstanceId"], DOC_INSTANCE)
                tags = {item["Key"]: item["Value"] for item in alarm["Tags"]}
                self.assertEqual(tags["sample_type"], "lab-sample")

    def test_alert_routing_yaml_is_generic_and_complete(self) -> None:
        path = ALARM_DIR / "alert-routing.yml"
        routing = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.assertEqual(routing["defaults"]["documentation_account_id"], DOC_ACCOUNT)
        self.assertEqual(routing["defaults"]["assigned_role"], "L1 Cloud Support")
        self.assertEqual(routing["defaults"]["escalate_to"], "Senior Engineer")
        routes = {item["match"]["severity"]: item for item in routing["routes"]}
        self.assertEqual(set(routes), {"critical", "high", "medium", "low"})
        self.assertEqual(routes["critical"]["respond_within"], "15m")
        self.assertEqual(routes["critical"]["escalate_after"], "15m")
        for route in routes.values():
            self.assertEqual(route["assigned_role"], "L1 Cloud Support")
            self.assertEqual(route["escalate_to"], "Senior Engineer")
            self.assertTrue(route["notes"])
        text = path.read_text(encoding="utf-8")
        self.assertIn("does not contact any", text.lower())
        self.assertNotRegex(text.lower(), r"pagerduty|datadog|nagios|opsgenie|victorops")

    def test_iam_policy_json_is_read_only_and_valid(self) -> None:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        self.assertEqual(policy["Version"], "2012-10-17")
        self.assertGreaterEqual(len(policy["Statement"]), 3)
        actions: list[str] = []
        for statement in policy["Statement"]:
            self.assertEqual(statement["Effect"], "Allow")
            self.assertIn("Sid", statement)
            self.assertTrue(statement["Action"])
            self.assertEqual(statement["Resource"], "*")
            actions.extend(statement["Action"])
        self.assertTrue(any(action.startswith("cloudwatch:") for action in actions))
        self.assertTrue(any(action.startswith("cloudtrail:") for action in actions))
        self.assertTrue(any(action.startswith("iam:") for action in actions))
        self.assertIn("cloudwatch:DescribeAlarms", actions)
        self.assertIn("cloudtrail:LookupEvents", actions)
        for action in actions:
            self.assertTrue(
                action.startswith(READ_ACTION_PREFIXES),
                f"{action} is not a read-only action",
            )
            self.assertNotIn("*", action.split(":", 1)[1])


class TicketLogTests(unittest.TestCase):
    def test_ticket_log_rows_are_labelled_samples(self) -> None:
        with TICKET_CSV.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(list(rows[0].keys()) if rows else [], REQUIRED_TICKET_FIELDS)
        self.assertGreaterEqual(len(rows), 4)
        types = {row["type"] for row in rows}
        priorities = {row["priority"] for row in rows}
        self.assertEqual(types, {"alert", "query"})
        self.assertTrue({"P1", "P2", "P3", "P4"}.issubset(priorities) or {"P1", "P3"}.issubset(priorities))
        self.assertTrue(any(row["type"] == "alert" for row in rows))
        self.assertTrue(any(row["type"] == "query" for row in rows))
        for row in rows:
            self.assertEqual(row["sample_type"], "sample-template")
            self.assertEqual(row["status"], "open")
            self.assertEqual(row["escalation"], "")
            self.assertIn(row["priority"], SLA_RESOLUTION)
            self.assertIn(row["type"], {"alert", "query"})
            self.assertIn("sample template", row["notes"].lower())
            self.assertIn("not a closed client ticket", row["notes"].lower())
            opened = parse_iso(row["open_time"])
            due = parse_iso(row["sla_target"])
            self.assertIsNotNone(opened.tzinfo)
            self.assertIsNotNone(due.tzinfo)
            self.assertEqual(due - opened, SLA_RESOLUTION[row["priority"]])
            asset = row["asset"]
            labelled = (
                "example.com" in asset
                or DOC_ACCOUNT in asset
                or DOC_INSTANCE in asset
                or any(token in asset for token in RFC5737_PREFIXES)
            )
            self.assertTrue(labelled, f"asset is not clearly synthetic: {asset}")

        text = TICKET_CSV.read_text(encoding="utf-8")
        self.assertIn("example.com", text)
        self.assertIn(DOC_ACCOUNT, text)
        self.assertTrue(any(prefix in text for prefix in RFC5737_PREFIXES))


class DocumentAndRepoTests(unittest.TestCase):
    def test_required_documents_and_templates_exist(self) -> None:
        expected = [
            ROOT / "docs" / "document-alert-or-query.md",
            ROOT / "docs" / "sla-tracking.md",
            ROOT / "docs" / "escalate-to-senior.md",
            ROOT / "docs" / "shift-handover.md",
            ROOT / "docs" / "aws-monitoring-and-logging.md",
            ROOT / "templates" / "ticket.md",
            ROOT / "templates" / "status-update.md",
            ROOT / "templates" / "escalation-note.md",
            ROOT / "templates" / "shift-handover.md",
            ROOT / "scripts" / "check_disk.sh",
            ROOT / "scripts" / "check_memory.sh",
            ROOT / "scripts" / "check_service.sh",
            ROOT / "LICENSE",
            ROOT / "README.md",
        ]
        for path in expected:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertTrue(path.is_file(), path)

        aws_notes = (ROOT / "docs" / "aws-monitoring-and-logging.md").read_text(encoding="utf-8")
        for term in ("CloudWatch", "CloudTrail", "IAM", "documentation only", "not evidence of a live AWS account"):
            self.assertIn(term, aws_notes)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("does not stand up cloud or container infrastructure", readme)
        self.assertIn("documentation only", readme)
        self.assertIn("sample-template", readme)

        handover = (ROOT / "docs" / "shift-handover.md").read_text(encoding="utf-8")
        self.assertIn("not evidence of a live 24/7 rota", handover)

        escalation = (ROOT / "docs" / "escalate-to-senior.md").read_text(encoding="utf-8")
        self.assertIn("Senior Engineer", escalation)

    def test_templates_are_blank(self) -> None:
        for path in (ROOT / "templates").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(template=path.name):
                self.assertIn("_", text)
                self.assertNotRegex(text, r"\b(AL|Q|INC|SR)-\d+\b")
                self.assertNotIn("closed client", text.lower())

    def test_repo_has_no_em_or_en_dashes(self) -> None:
        offenders = []
        for path in repo_text_files():
            text = path.read_text(encoding="utf-8", errors="replace")
            if EM_DASH in text or EN_DASH in text:
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])

    def test_repo_does_not_claim_a_deployment_or_client_work(self) -> None:
        banned = re.compile(
            r"nclouds|pagerduty|datadog|nagios|icinga|opsgenie|victorops|"
            r"terraform|cloudformation|docker-compose|dockerfile\b",
            re.IGNORECASE,
        )
        offenders = []
        for path in repo_text_files():
            if "tests" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if banned.search(text):
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])
        # Docker may appear only as a denial that this repo has no container stack.
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("docker", readme)


if __name__ == "__main__":
    unittest.main()
