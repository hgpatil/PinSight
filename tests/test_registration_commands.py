import contextlib
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("artifact_front", ROOT / "scripts/artifact.py")
M = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(M)

class RegistrationCommandTests(unittest.TestCase):
    def test_prepare_prints_protocol_clean_ready_commands(self):
        with tempfile.TemporaryDirectory() as td:
            release = Path(td) / "release"; output = Path(td) / "output"
            (release / "scripts").mkdir(parents=True); output.mkdir()
            for rel in ("Makefile", "SHA256SUMS", "scripts/artifact.py"):
                (release / rel).write_text("x")
            buf = io.StringIO()
            with mock.patch.dict(os.environ, {"OUTPUT_DIR": str(output)}, clear=False), \
                 mock.patch.object(M.subprocess, "run", return_value=type("CP",(),{"returncode":0})()), \
                 contextlib.redirect_stdout(buf):
                self.assertEqual(M.main(["mcp.prepare", "--artifact-dir", str(release)]), 0)
            text = buf.getvalue()
            self.assertIn("claude mcp add --transport stdio --scope project pinsight", text)
            self.assertIn("codex mcp add pinsight", text)
            self.assertIn("--no-print-directory --silent", text)
            self.assertIn(str(output / ".pinsight-mcp/connection.json"), text)

if __name__ == "__main__": unittest.main()
