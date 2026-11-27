# Getting started: install, connect, ask, observe, verify

## 1. Understand the two directories

The **research artifact** contains the release, Dockerfile, Intel Pin kit, STAPIN binary SDK, PinSight executable, workloads, validators, and five deterministic demonstrations. This **companion repository** supplies friendly Make targets and tutorials. Download version 1.0.0 from `https://doi.org/@ZENODO_VERSION_DOI@`, verify `@PUBLIC_ARCHIVE_SHA256@`, extract `@PUBLIC_ARCHIVE_FILENAME@`, and point `ARTIFACT_DIR` at its `release/` directory. The companion does not download or redistribute the artifact automatically.

Requirements are x86-64 Linux (`linux/amd64`), Python 3.10 or later, GNU Make, Docker Engine with a running daemon, network access while the image is built, and external disk space for the image and evidence. Runtime containers have no network.

From the companion repository, define absolute paths once:

```bash
export PINSIGHT_REPO="$PWD"
export ARTIFACT_DIR=/absolute/path/to/extracted/release
export ARTIFACT_RUNTIME_DIR=/absolute/path/to/external/runtime
mkdir -p "$ARTIFACT_RUNTIME_DIR"
```

`ARTIFACT_DIR` is immutable packaged content. `ARTIFACT_RUNTIME_DIR` holds checks, complete build logs, the verified Docker image identity, results, and receipts. Keep it outside the release and use the same absolute path for all commands.

## 2. Verify, build, and run deterministic demonstrations

First verify the package and Docker architecture; this does not run a workload:

```bash
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" check
```

Expected output includes `CHECK_PASS` and `linux/amd64`.

Build the unchanged Dockerfile and retain complete build logs:

```bash
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" docker.build
```

Expected output starts with `BUILD_START` and ends with `BUILD_PASS`, elapsed time, the content-addressed `sha256:...` image ID, and log paths. Use `VERBOSE=1` for full terminal output. A tag is only a convenience: the qualified image retained a stale `rc8-working` tag while its image label identified RC10.

Run the five demonstrations once, then summarize their scientific and cleanup receipts:

```bash
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" test
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" results
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" check
```

`test` runs PinSight deterministic synthesis, LULESH, xz, POV-Ray WT1, and POV-Ray WT4 in network-disabled containers. `results` reports PASS/FAIL, checks cleanup, and completes both formal POV-Ray finalizers. The final `check` confirms the release stayed unchanged. These commands need no model credentials.

Add `SUDO=1` to Docker-using Make commands only when interactive sudo is the administrator-approved method. Docker access is effectively root-equivalent.

## 3. Test detached Docker access before using MCP

`sudo -v` and a successful foreground `sudo docker ...` command do not prove that a local MCP subprocess can start Docker. The MCP launcher uses a new session with stdin unavailable for a password prompt. Test that exact condition before consuming an agent session.

For a prepared `SUDO=1` connection, run:

```bash
python3 - <<'PY'
import subprocess

r = subprocess.run(
    ["sudo", "-n", "docker", "version",
     "--format", "{{.Server.Version}}"],
    stdin=subprocess.DEVNULL,
    capture_output=True,
    text=True,
    start_new_session=True
)

print("DETACHED_EXIT:", r.returncode)
print("STDOUT:", r.stdout)
print("STDERR:", r.stderr)
PY
```

Success is `DETACHED_EXIT: 0`, a Docker server version on `STDOUT`, and empty `STDERR`. For direct Docker access, use the same detached test without sudo:

```bash
python3 - <<'PY'
import subprocess

r = subprocess.run(
    ["docker", "version", "--format", "{{.Server.Version}}"],
    stdin=subprocess.DEVNULL,
    capture_output=True,
    text=True,
    start_new_session=True
)

print("DETACHED_EXIT:", r.returncode)
print("STDOUT:", r.stdout)
print("STDERR:", r.stderr)
PY
```

If the test fails, stop before launching an agent and ask the system administrator for an approved access method. Host policy determines the remedy. This project does not recommend permanent passwordless sudo, Docker-group membership, a world-writable Docker socket, or disabled client sandboxing as universally safe solutions.

## 4. Prepare one MCP connection

Create distinct target and output directories outside the artifact:

```bash
export ANALYSIS_ROOT="$PWD/analysis"
export TARGET_DIR="$ANALYSIS_ROOT/target"
export OUTPUT_DIR="$ANALYSIS_ROOT/output"
mkdir -p "$TARGET_DIR" "$OUTPUT_DIR"

make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" \
  TARGET_DIR="$TARGET_DIR" OUTPUT_DIR="$OUTPUT_DIR" mcp.prepare
```

Add `SUDO=1` only if the successful detached preflight also used sudo. `mcp.prepare` validates nonoverlapping directories and the verified image, mounts `TARGET_DIR` read-only at `/pinsight/input`, mounts `OUTPUT_DIR` read-write at `/pinsight/output`, and writes `output/.pinsight-mcp/connection.json`.

Inspect the registration commands printed by `mcp.prepare`. With a nondefault runtime directory, ensure the quiet-Make command includes `ARTIFACT_RUNTIME_DIR=/absolute/path/to/external/runtime`.

The complete server form is:

```bash
/usr/bin/make --no-print-directory --silent -C "$PINSIGHT_REPO" \
  ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" \
  MCP_CONFIG="$OUTPUT_DIR/.pinsight-mcp/connection.json" mcp
```

Register that command as the agent's stdio MCP server. Quiet Make keeps stdout exclusively for MCP JSON-RPC, while diagnostics go to stderr.

## 5. What happens during an investigation

The agent runs on the host. The launcher starts one isolated PinSight container for that connection. PinSight uses STAPIN to discover source semantics, compiles agent-authored C++ Pintools inside the container, and executes the target under Intel Pin. Generated source, compiled tools, structured observations, captured output, and cleanup receipts remain below `OUTPUT_DIR/connections/` after the container is removed.

Follow the complete [packaged xz tutorial](tutorial-xz.md) or [Bring Your Own Binary tutorial](tutorial-byob.md). Use [Understanding results](understanding-results.md) to associate each result with its connection and invocation.
