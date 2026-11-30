#!/usr/bin/env python3
"""Non-destructive host prerequisite checks for the PinSight companion."""

from __future__ import annotations

import argparse
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys

TIMEOUT_SECONDS = 8
RECOMMENDED_FREE_BYTES = 5 * 1024**3


def run_bounded(argv: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a probe detached from the terminal, without interactive input."""
    return subprocess.run(
        argv,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SECONDS,
        start_new_session=True,
        check=False,
    )


class Checks:
    def __init__(self) -> None:
        self.failures = 0

    def pass_(self, name: str, detail: str) -> None:
        print(f"PASS {name}: {detail}")

    def warn(self, name: str, detail: str) -> None:
        print(f"WARN {name}: {detail}")

    def fail(self, name: str, detail: str, remedy: str) -> None:
        self.failures += 1
        print(f"FAIL {name}: {detail}")
        print(f"     Remedy: {remedy}")


def probe_command(checks: Checks, command: str, version_args: list[str]) -> None:
    path = shutil.which(command)
    if not path:
        checks.fail(command, "command not found", f"ask the administrator to install {command}")
        return
    try:
        result = run_bounded([path, *version_args])
    except (subprocess.TimeoutExpired, OSError) as exc:
        checks.fail(command, f"version probe failed: {exc}", f"verify the {command} installation and PATH")
        return
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip().splitlines()
        checks.fail(command, message[0] if message else f"exited {result.returncode}", f"repair the {command} installation")
        return
    first = (result.stdout or result.stderr).strip().splitlines()
    checks.pass_(command, first[0] if first else path)


def check_host(checks: Checks) -> None:
    system = platform.system()
    machine = platform.machine().lower()
    if system == "Linux" and machine in {"x86_64", "amd64"}:
        checks.pass_("host", f"{system} {machine}")
    else:
        checks.fail("host", f"found {system} {machine}", "use a Linux x86-64 host")

    if sys.version_info >= (3, 10):
        checks.pass_("python", platform.python_version())
    else:
        checks.fail("python", platform.python_version(), "install Python 3.10 or later and invoke make with PYTHON=/path/to/python3")


def check_make(checks: Checks) -> None:
    path = shutil.which("make")
    if not path:
        checks.fail("make", "command not found", "ask the administrator to install GNU Make")
        return
    try:
        result = run_bounded([path, "--version"])
    except (subprocess.TimeoutExpired, OSError) as exc:
        checks.fail("make", f"version probe failed: {exc}", "verify the GNU Make installation and PATH")
        return
    output = result.stdout or result.stderr
    if result.returncode == 0 and "GNU Make" in output:
        checks.pass_("make", output.strip().splitlines()[0])
    else:
        checks.fail("make", "GNU Make was not identified", "install GNU Make; other make implementations are not qualified")


def check_docker(checks: Checks) -> None:
    path = shutil.which("docker")
    if not path:
        checks.fail("docker", "executable not found", "install Docker using an administrator-approved method")
        return
    try:
        result = run_bounded([path, "version", "--format", "{{.Server.Version}}"])
    except subprocess.TimeoutExpired:
        checks.fail("docker", "detached daemon probe timed out", "verify that the Docker daemon is running and that detached access is authorized")
        return
    except OSError as exc:
        checks.fail("docker", f"detached daemon probe failed: {exc}", "verify the Docker installation")
        return
    if result.returncode == 0 and result.stdout.strip():
        checks.pass_("docker", f"detached daemon access; server {result.stdout.strip()}")
    else:
        detail = (result.stderr or result.stdout).strip().splitlines()
        summary = detail[0] if detail else f"exited {result.returncode}"
        checks.fail(
            "docker",
            f"detached daemon access failed: {summary}",
            "ask the administrator for an approved noninteractive Docker-access policy; do not rely on interactive sudo authentication",
        )


def check_storage(checks: Checks, path: Path) -> None:
    try:
        free = shutil.disk_usage(path).free
    except OSError as exc:
        checks.warn("storage", f"could not inspect {path}: {exc}")
        return
    gib = free / 1024**3
    if free >= RECOMMENDED_FREE_BYTES:
        checks.pass_("storage", f"{gib:.1f} GiB free at {path} (5 GiB recommended)")
    else:
        checks.warn(
            "storage",
            f"{gib:.1f} GiB free at {path}; 5 GiB is recommended for the 174 MiB archive, extraction, two roughly 0.6–0.8 GB images, build layers, and retained evidence",
        )


def check_live_agent(checks: Checks) -> None:
    path = shutil.which("codex")
    if not path:
        checks.fail("codex", "optional live-agent executable not found", "install Codex separately before attempting live tutorials")
        return
    try:
        result = run_bounded([path, "--version"])
    except (subprocess.TimeoutExpired, OSError) as exc:
        checks.fail("codex", f"version probe failed: {exc}", "repair the Codex installation")
        return
    if result.returncode == 0:
        text = (result.stdout or result.stderr).strip().splitlines()
        checks.pass_("codex", text[0] if text else path)
        checks.warn("codex-auth", "authentication was not tested; this preflight never invokes a model or reads credentials")
    else:
        checks.fail("codex", f"version probe exited {result.returncode}", "repair the Codex installation")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check PinSight host prerequisites without changing the host")
    parser.add_argument("--live-agent", action="store_true", help="also require the optional Codex CLI")
    parser.add_argument("--storage-path", type=Path, default=Path.cwd(), help="filesystem on which to report available storage")
    args = parser.parse_args(argv)

    checks = Checks()
    print("PinSight prerequisite preflight (read-only; no sudo, containers, builds, or installation)")
    check_host(checks)
    check_make(checks)
    probe_command(checks, "jq", ["--version"])
    probe_command(checks, "curl", ["--version"])
    probe_command(checks, "sha256sum", ["--version"])
    probe_command(checks, "tar", ["--version"])
    check_docker(checks)
    check_storage(checks, args.storage_path.resolve())
    if args.live_agent:
        check_live_agent(checks)
    else:
        checks.warn("live-agent", "Codex is optional and was not checked; use make preflight.live before a live tutorial")

    if checks.failures:
        print(f"SUMMARY FAIL: {checks.failures} mandatory prerequisite check(s) failed")
        return 1
    print("SUMMARY PASS: mandatory prerequisites are available")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
