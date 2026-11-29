#!/usr/bin/env python3
# Copyright (C) 2026 Harish Patil
# SPDX-License-Identifier: BSD-3-Clause
"""Private GitHub front end for an already obtained PinSight artifact.

This bootstrap does not download private drafts and does not duplicate the
qualified artifact launcher.  It validates an explicit extracted release
directory and delegates to that package's Makefile.
"""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys

COMMANDS = (
    "help", "check", "docker.build", "test", "pinsight", "results", "mcp.prepare", "mcp",
    "eval.build", "eval.run-all", "core.build", "core.check", "core.prepare", "core.mcp",
)


def help_text():
    print("""PinSight repository artifact front end

make help
make ARTIFACT_DIR=/absolute/path/to/extracted/release check
make ARTIFACT_DIR=/absolute/path/to/extracted/release docker.build
make ARTIFACT_DIR=/absolute/path/to/extracted/release test
make ARTIFACT_DIR=/absolute/path/to/extracted/release pinsight
make ARTIFACT_DIR=/absolute/path/to/extracted/release results
make ARTIFACT_DIR=/absolute/path/to/extracted/release TARGET_DIR=/absolute/input OUTPUT_DIR=/absolute/output mcp.prepare
make ARTIFACT_DIR=/absolute/path/to/extracted/release MCP_CONFIG=/absolute/output/.pinsight-mcp/connection.json mcp

For the conditional native-only Path B artifact:
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b eval.build
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b eval.run-all
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b core.build
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b core.check
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b TARGET_DIR=/absolute/input OUTPUT_DIR=/absolute/output core.prepare
make ARTIFACT_DIR=/absolute/path/to/extracted/path-b MCP_CONFIG=/absolute/output/.pinsight-mcp/connection.json core.mcp

Set SUDO=1 for the artifact launcher's interactive sudo-docker mode.
There is no public artifact download yet; private preview credentials are
never accepted or stored by this script.
""")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=COMMANDS)
    p.add_argument("--artifact-dir", default=os.environ.get("PINSIGHT_ARTIFACT_DIR", ""))
    a = p.parse_args(argv)
    if a.command == "help":
        help_text(); return 0
    if not a.artifact_dir:
        print("artifact not publicly available; provide ARTIFACT_DIR for an authorized extracted private artifact", file=sys.stderr)
        return 2
    root = Path(a.artifact_dir).expanduser().resolve()
    required = (root / "Makefile", root / "SHA256SUMS", root / "scripts" / "artifact.py")
    if not root.is_dir() or not all(x.is_file() for x in required):
        print("not a compatible extracted artifact release: " + str(root), file=sys.stderr)
        return 2
    # Delegation preserves the package-local, qualified implementation.
    # Make inherits TARGET_DIR, OUTPUT_DIR, MCP_CONFIG, SUDO and VERBOSE.  No
    # value is parsed or reconstructed here, preserving argv/path boundaries in
    # the package-owned implementation.
    # MCP stdout is a protocol channel.  Suppress GNU Make's directory and
    # recipe chatter for delegated commands; command diagnostics still flow
    # to stderr and the package launcher owns MCP stdout.
    rc = subprocess.run(
        ["make", "--no-print-directory", "--silent", "-C", str(root), a.command],
        check=False,
    ).returncode
    if rc == 0 and a.command in ("mcp.prepare", "core.prepare"):
        output = os.environ.get("OUTPUT_DIR", "")
        if output:
            config = Path(output).expanduser().resolve() / ".pinsight-mcp" / "connection.json"
            repo = Path(__file__).resolve().parents[1]
            base = ["/usr/bin/make", "--no-print-directory", "--silent", "-C", str(repo),
                    f"ARTIFACT_DIR={root}", f"MCP_CONFIG={config}",
                    "core.mcp" if a.command == "core.prepare" else "mcp"]
            command = " ".join(shlex.quote(x) for x in base)
            print("CLAUDE_CODE_REGISTER")
            print("claude mcp add --transport stdio --scope project pinsight -- " + command)
            print("CODEX_REGISTER")
            print("codex mcp add pinsight -- " + command)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
