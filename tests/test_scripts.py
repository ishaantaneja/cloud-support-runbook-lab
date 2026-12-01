"""Run the Linux check scripts offline against the local host."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK_DISK = ROOT / "scripts" / "check_disk.sh"
CHECK_MEMORY = ROOT / "scripts" / "check_memory.sh"
CHECK_SERVICE = ROOT / "scripts" / "check_service.sh"


def run_script(*args: str, check_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(check_path), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def parse_status_line(output: str) -> list[str]:
    line = output.strip().splitlines()[-1]
    fields = line.split("\t")
    if len(fields) != 8:
        raise AssertionError(f"expected 8 fields, got {len(fields)}: {output!r}")
    return fields


class DiskAndMemoryTests(unittest.TestCase):
    def test_check_disk_exit_code_matches_threshold(self) -> None:
        result = run_script("--path", "/", "--threshold", "80", check_path=CHECK_DISK)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        fields = parse_status_line(result.stdout)
        timestamp, sample_type, path, check, status, used, threshold, message = fields
        self.assertTrue(timestamp)
        self.assertEqual(sample_type, "lab-check")
        self.assertEqual(path, "/")
        self.assertEqual(check, "disk")
        self.assertEqual(threshold, "80")
        used_percent = int(used)
        self.assertGreaterEqual(used_percent, 0)
        self.assertLessEqual(used_percent, 100)
        if used_percent >= 80:
            self.assertEqual(result.returncode, 1)
            self.assertEqual(status, "alert")
        else:
            self.assertEqual(result.returncode, 0)
            self.assertEqual(status, "ok")
        self.assertIn("%", message)

        at_threshold = run_script("--path", "/", "--threshold", str(max(used_percent, 1)), check_path=CHECK_DISK)
        # A used value of 0 cannot meet a minimum threshold of 1, so only
        # assert an alert when the measured value is at least 1.
        if used_percent >= 1:
            self.assertEqual(at_threshold.returncode, 1, at_threshold.stdout + at_threshold.stderr)
            self.assertEqual(parse_status_line(at_threshold.stdout)[4], "alert")

        always_ok = run_script("--path", "/", "--threshold", "100", check_path=CHECK_DISK)
        if used_percent < 100:
            self.assertEqual(always_ok.returncode, 0, always_ok.stdout + always_ok.stderr)
            self.assertEqual(parse_status_line(always_ok.stdout)[4], "ok")

    def test_check_memory_exit_code_matches_threshold(self) -> None:
        result = run_script("--threshold", "80", check_path=CHECK_MEMORY)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        fields = parse_status_line(result.stdout)
        timestamp, sample_type, target, check, status, used, threshold, message = fields
        self.assertEqual(sample_type, "lab-check")
        self.assertEqual(target, "localhost")
        self.assertEqual(check, "memory")
        self.assertEqual(threshold, "80")
        used_percent = int(used)
        self.assertGreaterEqual(used_percent, 0)
        self.assertLessEqual(used_percent, 100)
        if used_percent >= 80:
            self.assertEqual(result.returncode, 1)
            self.assertEqual(status, "alert")
        else:
            self.assertEqual(result.returncode, 0)
            self.assertEqual(status, "ok")
        self.assertIn("Used memory", message)

        if used_percent >= 1:
            at_threshold = run_script("--threshold", str(used_percent), check_path=CHECK_MEMORY)
            self.assertEqual(at_threshold.returncode, 1, at_threshold.stdout + at_threshold.stderr)

        if used_percent < 100:
            always_ok = run_script("--threshold", "100", check_path=CHECK_MEMORY)
            self.assertEqual(always_ok.returncode, 0, always_ok.stdout + always_ok.stderr)

    def test_check_disk_and_memory_reject_bad_usage(self) -> None:
        missing_path = run_script("--path", "/this/path/does/not/exist", check_path=CHECK_DISK)
        bad_disk = run_script("--threshold", "0", check_path=CHECK_DISK)
        bad_memory = run_script("--threshold", "101", check_path=CHECK_MEMORY)
        unexpected = run_script("extra", check_path=CHECK_DISK)
        self.assertEqual(missing_path.returncode, 2)
        self.assertEqual(bad_disk.returncode, 2)
        self.assertEqual(bad_memory.returncode, 2)
        self.assertEqual(unexpected.returncode, 2)

    def test_help_exits_zero(self) -> None:
        for script in (CHECK_DISK, CHECK_MEMORY, CHECK_SERVICE):
            result = run_script("--help", check_path=script)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Usage", result.stdout)


class ServiceCheckTests(unittest.TestCase):
    def test_pidfile_reports_up_and_down(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            running = Path(tmp) / "running.pid"
            missing = Path(tmp) / "missing.pid"
            stale = Path(tmp) / "stale.pid"
            running.write_text(f"{os.getpid()}\n", encoding="utf-8")
            stale.write_text("999999\n", encoding="utf-8")

            up = run_script("--pidfile", str(running), check_path=CHECK_SERVICE)
            self.assertEqual(up.returncode, 0, up.stderr)
            up_fields = parse_status_line(up.stdout)
            self.assertEqual(up_fields[1], "lab-check")
            self.assertEqual(up_fields[2], str(running))
            self.assertEqual(up_fields[3], "pidfile")
            self.assertEqual(up_fields[4], "up")
            self.assertIn(f"pid={os.getpid()}", up_fields[5])

            down_missing = run_script("--pidfile", str(missing), check_path=CHECK_SERVICE)
            self.assertEqual(down_missing.returncode, 1, down_missing.stdout + down_missing.stderr)
            self.assertEqual(parse_status_line(down_missing.stdout)[4], "down")

            down_stale = run_script("--pidfile", str(stale), check_path=CHECK_SERVICE)
            self.assertEqual(down_stale.returncode, 1, down_stale.stdout + down_stale.stderr)
            stale_fields = parse_status_line(down_stale.stdout)
            self.assertEqual(stale_fields[4], "down")
            self.assertEqual(stale_fields[5], "pid=999999")

    def test_process_name_reports_up_and_down(self) -> None:
        missing = run_script(
            "--process",
            "this-process-name-does-not-exist-xyz",
            check_path=CHECK_SERVICE,
        )
        self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
        fields = parse_status_line(missing.stdout)
        self.assertEqual(fields[3], "process")
        self.assertEqual(fields[4], "down")

        # The test runner itself is a python3 process, so an exact name match
        # should report up without starting a helper.
        running = run_script("--process", "python3", check_path=CHECK_SERVICE)
        self.assertEqual(running.returncode, 0, running.stderr)
        up_fields = parse_status_line(running.stdout)
        self.assertEqual(up_fields[3], "process")
        self.assertEqual(up_fields[4], "up")

    def test_check_service_rejects_bad_usage(self) -> None:
        none = run_script(check_path=CHECK_SERVICE)
        unknown = run_script("--wat", "x", check_path=CHECK_SERVICE)
        bad_pidfile = None
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write("not-a-pid\n")
            bad_pidfile = handle.name
        try:
            bad = run_script("--pidfile", bad_pidfile, check_path=CHECK_SERVICE)
        finally:
            os.unlink(bad_pidfile)
        self.assertEqual(none.returncode, 2)
        self.assertEqual(unknown.returncode, 2)
        self.assertEqual(bad.returncode, 2)


if __name__ == "__main__":
    unittest.main()
