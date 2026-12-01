#!/usr/bin/env bash
# Report whether a local service is up.
# Resolution order for a bare name: systemd unit when systemctl can see it,
# otherwise an exact process-name match. Use --pidfile or --process to skip
# systemd. Prints one tab-separated status line. Exit 0 if the service is up,
# 1 if it is down, 2 on usage errors. This script does not call a network service.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  check_service.sh NAME
  check_service.sh --pidfile PATH
  check_service.sh --process NAME

  NAME           systemd unit or exact process name
  --pidfile PATH Treat the service as up if the PID in PATH is running
  --process NAME Treat the service as up if an exact process name matches

The status line fields are:
  timestamp  sample_type  target  check  status  detail  threshold  message
USAGE
}

mode=""
target=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --pidfile)
      mode="pidfile"
      target="${2:-}"
      shift 2
      ;;
    --process)
      mode="process"
      target="${2:-}"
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
      if [[ -n "$mode" || -n "$target" ]]; then
        echo "Unexpected argument: $1" >&2
        usage >&2
        exit 2
      fi
      mode="name"
      target="$1"
      shift
      ;;
  esac
done

if [[ -z "$mode" || -z "$target" ]]; then
  usage >&2
  exit 2
fi

timestamp="$(date -Iseconds)"
sample_type="lab-check"

emit() {
  local check="$1" status="$2" detail="$3" message="$4"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$timestamp" "$sample_type" "$target" "$check" "$status" "$detail" "" "$message"
}

pid_is_running() {
  local pid="$1"
  [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null
}

check_pidfile() {
  local pidfile="$1"
  if [[ ! -f "$pidfile" ]]; then
    emit "pidfile" "down" "" "PID file ${pidfile} is missing"
    return 1
  fi
  local pid
  pid="$(tr -d '[:space:]' < "$pidfile")"
  if ! [[ "$pid" =~ ^[0-9]+$ ]]; then
    echo "PID file ${pidfile} does not contain a PID" >&2
    return 2
  fi
  if pid_is_running "$pid"; then
    emit "pidfile" "up" "pid=${pid}" "Process ${pid} from ${pidfile} is running"
    return 0
  fi
  emit "pidfile" "down" "pid=${pid}" "Process ${pid} from ${pidfile} is not running"
  return 1
}

check_process() {
  local name="$1"
  local pids
  if pids="$(pgrep -x -- "$name" 2>/dev/null)"; then
    local first
    first="$(head -n 1 <<<"$pids")"
    emit "process" "up" "pid=${first}" "Process ${name} is running"
    return 0
  fi
  emit "process" "down" "" "Process ${name} is not running"
  return 1
}

# Returns 0 if systemctl reports the unit as active, 1 if the unit exists
# and is not active, or if systemctl cannot see the unit. When the unit
# exists, sets unit_state so the caller can tell those two cases apart.
unit_state=""
lookup_systemd_unit() {
  local name="$1"
  unit_state=""
  if ! command -v systemctl >/dev/null 2>&1; then
    return 1
  fi
  local show
  if ! show="$(systemctl show --property=LoadState,ActiveState,SubState,MainPID -- "$name" 2>/dev/null)"; then
    return 1
  fi
  local load_state active_state sub_state main_pid
  load_state="$(awk -F= '/^LoadState=/ { print $2; exit }' <<<"$show")"
  active_state="$(awk -F= '/^ActiveState=/ { print $2; exit }' <<<"$show")"
  sub_state="$(awk -F= '/^SubState=/ { print $2; exit }' <<<"$show")"
  main_pid="$(awk -F= '/^MainPID=/ { print $2; exit }' <<<"$show")"
  if [[ "$load_state" != "loaded" && "$load_state" != "masked" ]]; then
    return 1
  fi
  unit_state="$active_state"
  if [[ "$unit_state" == "active" ]]; then
    emit "systemd" "up" "state=${unit_state}/${sub_state} pid=${main_pid}" "Unit ${name} is active"
    return 0
  fi
  emit "systemd" "down" "state=${unit_state}/${sub_state}" "Unit ${name} is ${unit_state}"
  return 1
}

case "$mode" in
  pidfile)
    check_pidfile "$target"
    ;;
  process)
    check_process "$target"
    ;;
  name)
    if lookup_systemd_unit "$target"; then
      exit 0
    fi
    # lookup returns 1 both for "unit exists and is down" and "no such unit".
    # If we already emitted a systemd line, keep that result.
    if [[ -n "$unit_state" ]]; then
      exit 1
    fi
    check_process "$target"
    ;;
  *)
    echo "internal error: unknown mode ${mode}" >&2
    exit 2
    ;;
esac
