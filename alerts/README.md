# Sample alert definitions

The JSON files in this directory follow the shape of an AWS CloudWatch `PutMetricAlarm` request. [alert-routing.yml](alert-routing.yml) is a generic lab routing file. None of these files are attached to an AWS account or to an external alert-management system, and they do not send notifications.

Values use the AWS documentation account ID `123456789012` and the documentation instance ID `i-1234567890abcdef0`. Thresholds are lab samples, not customer SLAs.

| File | What it describes |
| --- | --- |
| [cpu-utilization-alarm.json](cpu-utilization-alarm.json) | Average EC2 CPU at or above 80% for 10 minutes |
| [memory-used-alarm.json](memory-used-alarm.json) | CloudWatch agent memory used at or above 85% for 10 minutes |
| [disk-used-alarm.json](disk-used-alarm.json) | CloudWatch agent root-disk used at or above 85% for 10 minutes |
| [instance-status-check-alarm.json](instance-status-check-alarm.json) | EC2 instance status check failed for 2 minutes |
| [alert-routing.yml](alert-routing.yml) | Lab roles and practice response / escalation timings by severity |
