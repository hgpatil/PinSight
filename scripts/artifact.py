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
import subprocess
import sys

COMMANDS = ("help", "check", "docker.build", "test", "pinsight", "results")


def help_text():
    print("""PinSight repository artifact front end

make help
make ARTIFACT_DIR=/absolute/path/to/extracted/release check
make ARTIFACT_DIR=/absolute/path/to/extracted/release docker.build
make ARTIFACT_DIR=/absolute/path/to/extracted/release test
make ARTIFACT_DIR=/absolute/path/to/extracted/release pinsight
make ARTIFACT_DIR=/absolute/path/to/extracted/release results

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
    return subprocess.run(["make", "-C", str(root), a.command], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
