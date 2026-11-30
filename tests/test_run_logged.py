import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("run_logged", ROOT / "scripts/run_logged.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class LoggedRunnerTests(unittest.TestCase):
    def run_case(self, target, content, returncode=0):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            artifact = root / "artifact"
            artifact.mkdir()
            (artifact / "Makefile").write_text("all:\n\t@true\n")
            logs = root / "logs"

            def fake_run(_command, stdout, **_kwargs):
                stdout.write(content.encode())
                return subprocess.CompletedProcess([], returncode)

            output, error = io.StringIO(), io.StringIO()
            with mock.patch.object(M.subprocess, "run", side_effect=fake_run), \
                 contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                status = M.main(["--artifact-dir", str(artifact), "--target", target, "--log-dir", str(logs)])
            log_files = list(logs.glob("*.log"))
            log_text = [path.read_text() for path in log_files]
            return status, output.getvalue(), error.getvalue(), log_text

    def test_eval_summary_requires_four_validator_markers(self):
        text = "".join(f"EVALUATION_PASS case-{n}\n" for n in range(4))
        status, output, _error, logs = self.run_case("eval.run-all", text)
        self.assertEqual(status, 0)
        self.assertIn("VALIDATORS_PASS", output)
        self.assertEqual(len(logs), 1)

    def test_missing_validator_marker_fails(self):
        status, _output, error, _logs = self.run_case("eval.run-all", "EVALUATION_PASS only-one\n")
        self.assertEqual(status, 2)
        self.assertIn("expected four", error)

    def test_core_check_requires_completion_marker(self):
        status, output, _error, _logs = self.run_case("core.check", "CORE_INSTALL_CHECK_PASS\n")
        self.assertEqual(status, 0)
        self.assertIn("CHECK_PASS", output)

    def test_command_failure_is_preserved(self):
        status, _output, error, logs = self.run_case("eval.build", "build failed\n", 7)
        self.assertEqual(status, 7)
        self.assertIn("exit=7", error)
        self.assertEqual(logs[0], "build failed\n")


if __name__ == "__main__":
    unittest.main()
