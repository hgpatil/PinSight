#!/usr/bin/env python3
"""Run selected artifact targets with full logs and concise terminal status."""

from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import subprocess
import sys
import time

TARGETS = {"eval.build", "eval.run-all", "core.build", "core.check"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", required=True, type=Path)
    parser.add_argument("--target", required=True, choices=sorted(TARGETS))
    parser.add_argument("--log-dir", type=Path, default=Path(".artifacts/logs"))
    args = parser.parse_args(argv)

    artifact = args.artifact_dir.expanduser().resolve()
    if not (artifact / "Makefile").is_file():
        print(f"FAIL {args.target}: incompatible artifact directory: {artifact}", file=sys.stderr)
        return 2
    args.log_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    log = args.log_dir / f"{stamp}-{args.target}.log"
    launcher = Path(__file__).with_name("artifact.py")
    command = [sys.executable, str(launcher), args.target, "--artifact-dir", str(artifact)]

    print(f"START {args.target} (full log: {log})", flush=True)
    started = time.monotonic()
    with log.open("wb") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=False)
    elapsed = time.monotonic() - started
    if result.returncode != 0:
        code = 128 + (-result.returncode) if result.returncode < 0 else result.returncode
        print(f"FAIL {args.target}: exit={code} elapsed={elapsed:.3f}s log={log}", file=sys.stderr)
        return code

    text = log.read_text(errors="replace")
    if args.target == "eval.run-all":
        markers = [line for line in text.splitlines() if line.startswith("EVALUATION_PASS ")]
        if len(markers) != 4:
            print(f"FAIL {args.target}: expected four validator PASS markers, found {len(markers)}; log={log}", file=sys.stderr)
            return 2
        print(f"VALIDATORS_PASS {args.target}: 4/4 elapsed={elapsed:.3f}s log={log}")
    elif args.target == "core.check":
        if "CORE_INSTALL_CHECK_PASS" not in text.splitlines():
            print(f"FAIL {args.target}: completion marker missing; log={log}", file=sys.stderr)
            return 2
        print(f"CHECK_PASS {args.target}: elapsed={elapsed:.3f}s log={log}")
    else:
        print(f"COMMAND_PASS {args.target}: elapsed={elapsed:.3f}s log={log}")
        print("NOTE command success is not by itself a scientific validation result")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
