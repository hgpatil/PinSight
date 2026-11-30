import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("pinsight_preflight", ROOT / "scripts/preflight.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def completed(stdout="ok\n", stderr="", returncode=0):
    return subprocess.CompletedProcess([], returncode, stdout, stderr)


class PreflightTests(unittest.TestCase):
    def common_patches(self, run_result=None):
        return (
            mock.patch.object(M.platform, "system", return_value="Linux"),
            mock.patch.object(M.platform, "machine", return_value="x86_64"),
            mock.patch.object(M.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}"),
            mock.patch.object(M.shutil, "disk_usage", return_value=type("DU", (), {"free": 10 * 1024**3})()),
            mock.patch.object(M, "run_bounded", side_effect=run_result or (lambda argv: completed("GNU Make 4.4\n" if argv[-1] == "--version" and argv[0].endswith("make") else "1.0\n"))),
        )

    def test_successful_deterministic_preflight(self):
        patches = self.common_patches()
        output = io.StringIO()
        with patches[0], patches[1], patches[2], patches[3], patches[4], contextlib.redirect_stdout(output):
            self.assertEqual(M.main(["--storage-path", "."]), 0)
        self.assertIn("SUMMARY PASS", output.getvalue())
        self.assertIn("WARN live-agent", output.getvalue())

    def test_missing_required_utility_fails(self):
        patches = self.common_patches()
        which = lambda name: None if name == "jq" else f"/usr/bin/{name}"
        output = io.StringIO()
        with patches[0], patches[1], mock.patch.object(M.shutil, "which", side_effect=which), patches[3], patches[4], contextlib.redirect_stdout(output):
            self.assertEqual(M.main([]), 1)
        self.assertIn("FAIL jq", output.getvalue())
        self.assertIn("Remedy:", output.getvalue())

    def test_detached_docker_authorization_failure(self):
        def runner(argv):
            if argv[0].endswith("make"):
                return completed("GNU Make 4.4\n")
            if argv[0].endswith("docker"):
                return completed("", "permission denied while trying to connect to the Docker daemon\n", 1)
            return completed("1.0\n")

        patches = self.common_patches(runner)
        output = io.StringIO()
        with patches[0], patches[1], patches[2], patches[3], patches[4], contextlib.redirect_stdout(output):
            self.assertEqual(M.main([]), 1)
        self.assertIn("FAIL docker: detached daemon access failed", output.getvalue())
        self.assertIn("administrator", output.getvalue())

    def test_probe_is_detached_bounded_and_noninteractive(self):
        with mock.patch.object(M.subprocess, "run", return_value=completed()) as run:
            M.run_bounded(["docker", "version"])
        kwargs = run.call_args.kwargs
        self.assertIs(kwargs["stdin"], subprocess.DEVNULL)
        self.assertTrue(kwargs["start_new_session"])
        self.assertEqual(kwargs["timeout"], M.TIMEOUT_SECONDS)
        self.assertTrue(kwargs["capture_output"])

    def test_low_storage_is_warning_not_failure(self):
        checks = M.Checks()
        output = io.StringIO()
        with mock.patch.object(M.shutil, "disk_usage", return_value=type("DU", (), {"free": 1024**3})()), contextlib.redirect_stdout(output):
            M.check_storage(checks, Path("."))
        self.assertEqual(checks.failures, 0)
        self.assertIn("WARN storage", output.getvalue())


if __name__ == "__main__":
    unittest.main()
