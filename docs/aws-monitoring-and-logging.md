# AWS monitoring and logging notes (CloudWatch, CloudTrail, IAM)

Study notes for this lab. They are documentation only, and they are not evidence of a live AWS account, a configured trail, or an attached IAM policy. Sample files under [alerts/](../alerts/) and [policies/](../policies/) are documentation examples only. They are not deployed.

Official starting points:

- [Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [Using CloudWatch alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)
- [CloudWatch Logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html)
- [Metrics collected by the CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)
- [AWS CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [CloudTrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html)
- [IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html)
- [IAM policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

Placeholder identifiers in these notes and in the sample files follow AWS documentation style: account `123456789012` and instance `i-1234567890abcdef0`. Hostnames use `example.com`.

## CloudWatch

CloudWatch collects metrics, holds logs, and evaluates alarms.

A metric is a time-ordered set of data points in a namespace. AWS services publish their own namespaces (for example `AWS/EC2` for `CPUUtilization` and `StatusCheckFailed`). Guest operating-system metrics such as `mem_used_percent` and `disk_used_percent` come from the CloudWatch agent and use the `CWAgent` namespace. Dimensions (instance ID, mount path, host name) distinguish one series from another.

An alarm watches a metric and moves between `OK`, `ALARM` and `INSUFFICIENT_DATA`. The important fields on a threshold alarm are the metric, statistic, period, evaluation periods, datapoints to alarm, threshold, comparison operator, and how missing data is treated. The JSON files in [alerts/](../alerts/) follow the `PutMetricAlarm` shape. Actions are left empty and `ActionsEnabled` is `false` so the samples do not imply a notification target.

CloudWatch Logs stores log events in log groups and log streams. A metric filter can turn a matching log pattern into a metric, which an alarm can then watch. These notes do not include a live log group.

When a lab alert points at disk, memory or a service, confirm it on the host with the scripts in [scripts/](../scripts/) before you escalate.

## CloudTrail

CloudTrail records AWS API activity. Event history in the console shows management events for the last 90 days without creating a trail. A trail is a saved configuration that can deliver events to S3 (and optionally to CloudWatch Logs) for longer retention, usually as a multi-region trail with log-file validation turned on. This repository does not create a trail.

Management events cover control-plane calls (for example IAM policy changes or `PutMetricAlarm`). Data events cover resource-level operations such as S3 object access and are off unless you select them.

For L1 investigation, the useful fields on an event are `eventTime`, `userIdentity`, `eventName`, `eventSource`, `sourceIPAddress`, `awsRegion`, `errorCode` and `errorMessage`. `LookupEvents` is the read API that searches recent management events. A typical first question on an access-denied report is whether CloudTrail shows the same `eventName` and `errorCode` for that principal at that time.

## IAM

IAM is how AWS authenticates principals and authorizes API calls. Identities are users, groups and roles. Permissions are JSON policy documents with `Effect`, `Action`, `Resource` and optional `Condition`. An explicit deny always wins over an allow.

[policies/iam-readonly-monitoring.json](../policies/iam-readonly-monitoring.json) is a sample identity-based policy that allows read-only CloudWatch, CloudWatch Logs, CloudTrail and a few IAM lookup calls. It is not attached to a user or role in any account.

For support work, prefer a role over a long-lived access key, and keep access keys out of tickets and runbooks. Multi-factor authentication should be on for any human user that can change IAM or logging configuration.

When a query is "this user cannot call DescribeAlarms" or "who changed this policy", read the IAM policy and the CloudTrail event together rather than guessing. If the next step is a policy change, escalate to a senior engineer instead of editing IAM yourself.
