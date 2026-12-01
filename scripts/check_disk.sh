#!/usr/bin/env bash
# Report used disk space for a mount path on the local host.
# Prints one tab-separated status line. Exit 0 if under the threshold, 1 if at
# or above it, 2 on usage errors. This script does not call a network service.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: check_disk.sh [--path MOUNT] [--threshold PERCENT]

  --path MOUNT         Path to check (default: /)
  --threshold PERCENT  Used-space percent that raises an alert (default: 80)

The status line fields are:
  timestamp  sample_type  path  check  status  used_percent  threshold  message
USAGE
}

path="/"
threshold=80

while [[ $# -gt 0 ]]; do
  case "$1" in
    --path)
      path="${2:-}"
      shift 2
      ;;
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

if [[ -z "$path" ]]; then
  echo "path must not be empty" >&2
  exit 2
fi

if ! is_number "$threshold" || [[ "$threshold" -lt 1 || "$threshold" -gt 100 ]]; then
  echo "threshold must be an integer between 1 and 100" >&2
  exit 2
fi

if [[ ! -e "$path" ]]; then
  echo "path does not exist: ${path}" >&2
  exit 2
fi

timestamp="$(date -Iseconds)"
sample_type="lab-check"

# POSIX df. The second line holds the filesystem that contains $path.
df_line="$(df -P "$path" | awk 'NR==2 { print }')"
if [[ -z "$df_line" ]]; then
  echo "could not read df output for ${path}" >&2
  exit 2
fi

used_percent="$(awk '{ cap=$(NF-1); gsub("%", "", cap); print cap }' <<<"$df_line")"
mount_point="$(awk '{ print $NF }' <<<"$df_line")"

if ! is_number "$used_percent"; then
  echo "could not parse used percent from df: ${df_line}" >&2
  exit 2
fi

emit() {
  local status="$1" message="$2"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$timestamp" "$sample_type" "$path" "disk" "$status" "$used_percent" "$threshold" "$message"
}

if [[ "$used_percent" -ge "$threshold" ]]; then
  emit "alert" "Used disk on ${mount_point} is ${used_percent}% (threshold ${threshold}%)"
  exit 1
fi

emit "ok" "Used disk on ${mount_point} is ${used_percent}% (threshold ${threshold}%)"
exit 0
