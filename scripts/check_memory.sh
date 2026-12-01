#!/usr/bin/env bash
# Report used memory on the local host from /proc/meminfo.
# Used percent is 100 * (1 - MemAvailable / MemTotal).
# Prints one tab-separated status line. Exit 0 if under the threshold, 1 if at
# or above it, 2 on usage errors. This script does not call a network service.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: check_memory.sh [--threshold PERCENT]

  --threshold PERCENT  Used-memory percent that raises an alert (default: 80)

The status line fields are:
  timestamp  sample_type  target  check  status  used_percent  threshold  message
USAGE
}

threshold=80

while [[ $# -gt 0 ]]; do
  case "$1" in
    --threshold)
      threshold="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
    *)
      echo "Unexpected argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

is_number() {
  [[ "$1" =~ ^[0-9]+$ ]]
}

if ! is_number "$threshold" || [[ "$threshold" -lt 1 || "$threshold" -gt 100 ]]; then
  echo "threshold must be an integer between 1 and 100" >&2
  exit 2
fi

if [[ ! -r /proc/meminfo ]]; then
  echo "cannot read /proc/meminfo" >&2
  exit 2
fi

timestamp="$(date -Iseconds)"
sample_type="lab-check"
meminfo="$(cat /proc/meminfo)"
mem_total_kb="$(awk '/^MemTotal:/ { print $2; exit }' <<<"$meminfo")"
mem_available_kb="$(awk '/^MemAvailable:/ { print $2; exit }' <<<"$meminfo")"

if ! is_number "${mem_total_kb:-}" || ! is_number "${mem_available_kb:-}" || [[ "$mem_total_kb" -le 0 ]]; then
  echo "could not parse MemTotal and MemAvailable from /proc/meminfo" >&2
  exit 2
fi

used_percent="$(awk -v total="$mem_total_kb" -v avail="$mem_available_kb" 'BEGIN {
  printf "%d", int(((total - avail) * 100 / total) + 0.5)
}')"

emit() {
  local status="$1" message="$2"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$timestamp" "$sample_type" "localhost" "memory" "$status" "$used_percent" "$threshold" "$message"
}

if [[ "$used_percent" -ge "$threshold" ]]; then
  emit "alert" "Used memory is ${used_percent}% (threshold ${threshold}%)"
  exit 1
fi

emit "ok" "Used memory is ${used_percent}% (threshold ${threshold}%)"
exit 0
