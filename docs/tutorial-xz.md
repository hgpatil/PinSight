# Tutorial: investigate the packaged xz binary

This tutorial is self-contained after installation. The exact target and input already exist in the verified Docker image; the agent receives no prior answer, generated Pintool, register mapping, or historical count.

## 1. Create a fresh investigation workspace

Run from the companion repository:

```bash
export PINSIGHT_REPO="$PWD"
export ARTIFACT_DIR=/absolute/path/to/extracted/release
export ARTIFACT_RUNTIME_DIR=/absolute/path/to/external/runtime
export INVESTIGATION_PARENT="$PWD/pinsight-investigations"
mkdir -p "$INVESTIGATION_PARENT"
export XZ_ROOT="$(mktemp -d "$INVESTIGATION_PARENT/xz.XXXXXX")"
export TARGET_DIR="$XZ_ROOT/target"
export OUTPUT_DIR="$XZ_ROOT/output"
export AGENT_WORKSPACE="$XZ_ROOT/agent-workspace"
export CODEX_HOME="$XZ_ROOT/codex-home"

mkdir -p "$ARTIFACT_RUNTIME_DIR" "$TARGET_DIR" "$OUTPUT_DIR" \
  "$AGENT_WORKSPACE" "$CODEX_HOME"
chmod 700 "$CODEX_HOME"
```

The target mount is intentionally empty because this tutorial uses packaged container paths. It must still exist for the generic launcher.

## 2. Prepare and register PinSight

First run the real detached Docker preflight in [Getting started §3](getting-started.md#3-test-detached-docker-access-before-using-mcp). Then prepare a fresh connection:

```bash
cd "$PINSIGHT_REPO"
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" \
  TARGET_DIR="$TARGET_DIR" OUTPUT_DIR="$OUTPUT_DIR" mcp.prepare
python3 -m json.tool "$OUTPUT_DIR/.pinsight-mcp/connection.json" | sed -n '1,120p'
```

Append `SUDO=1` only if the sudo detached preflight passed. Ensure the generated quiet-Make registration includes the nondefault `ARTIFACT_RUNTIME_DIR`. For the fully qualified Codex four-tool configuration and protected authentication procedure, follow [Bring Your Own Binary §4](tutorial-byob.md#4-configure-an-isolated-codex-client), substituting these `XZ_ROOT`, `OUTPUT_DIR`, and `AGENT_WORKSPACE` values. Run `CODEX_HOME="$CODEX_HOME" codex mcp list` before starting. That command confirms registration only; verify actual initialization, tool calls, and responses in the investigation chronology and retained connection evidence.

## 3. Create the answer-free prompt

The exact invocation is:

```text
LC_ALL=C
cwd=/opt/public-artifact
/opt/public-artifact/bin/xz -6 -c /opt/public-artifact/inputs/lulesh-source.tar
```

Create the complete prompt:

```bash
cat > "$AGENT_WORKSPACE/INVESTIGATION.md" <<'EOF'
You are the investigation agent in this session. Use the configured PinSight MCP tools directly; do not start another agent or relay.

Analyze this exact invocation:
- executable: `/opt/public-artifact/bin/xz`
- arguments: `-6 -c /opt/public-artifact/inputs/lulesh-source.tar`
- working directory: `/opt/public-artifact`
- locale: `LC_ALL=C`

Question: During this execution, how many times is `bt_find_func` entered, and does its `son` pointer remain constant across those entries?

Independently explore the source semantics and construct runtime instrumentation. Generated C++ must emit exactly one newline-terminated JSON object through `pinsight_result_stream`; do not place structured results on target stdout. Preserve ordinary target writes. Retain generated source, compiler evidence, structured result, captured output, statuses, and cleanup evidence. Distinguish STAPIN semantic discovery or expression evaluation from native Pin observation. Call `end_session` before finishing and answer only from runtime evidence.
EOF
```

## 4. Start the agent

Use the qualified noninteractive command from [Bring Your Own Binary §6](tutorial-byob.md#6-run-the-qualified-noninteractive-workflow) in this `AGENT_WORKSPACE`. It retains `codex-investigation.jsonl`, stderr, exit status, and elapsed time. The same section includes a compact final-answer extractor. An interactive on-request path is possible but was not fully qualified and has version-dependent permission behavior.

## 5. What happens

The agent calls `start_session` with the exact executable, arguments, cwd, and locale; uses semantic operations to understand `bt_find_func` and `son`; authors C++ instrumentation; and calls `synthesize_tool`. PinSight compiles the Pintool against Intel Pin/STAPIN, runs xz, returns the dedicated structured result, and retains generated source, ELF, output, and receipts. The agent then calls `end_session`.

In the qualified RC10 investigations, STAPIN identified `son` as a pointer associated with `bt_find_func`. Agent-authored native Pin instrumentation measured the full population. Both agents reported **155,234 entries**, one distinct pointer value, and zero changes from the first value. A bounded STAPIN expression evaluation provided an additional first-ten-values cross-check in one investigation; the full-population result was native Pin observation.

The 155,234 count applies only to this packaged binary, input, arguments, cwd, and environment. It is not a historical paper-evaluation count.

## 6. Select and inspect the intended connection

Do not blindly select the newest directory when more than one connection exists. List candidates with their launch and cleanup timestamps:

```bash
find "$OUTPUT_DIR/connections" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort
```

Match the candidate to the agent transcript time, `launch.json` target/output paths and image, and `cleanup.json`. Once identified, set it explicitly:

```bash
export CONNECTION="$OUTPUT_DIR/connections/CONNECTION_ID_FROM_THE_MATCHED_RECEIPTS"
python3 -m json.tool "$CONNECTION/launch.json" | sed -n '1,120p'
python3 -m json.tool "$CONNECTION/cleanup.json" | sed -n '1,120p'
find "$CONNECTION/build/pinsight_gen" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/results" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/application-output" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
```

Use the invocation identifier in MCP execution metadata to associate one `.result.json`, `.complete`, `.stdout.bin`, and `.stderr.bin`; use the tool identifier to associate `synth_*.cpp` and `libsynth_*.so`. Pretty-print only the selected small result:

```bash
python3 -m json.tool "$CONNECTION/build/results/INVOCATION_ID.result.json" | sed -n '1,200p'
sed -n '1,240p' "$CONNECTION/build/pinsight_gen/synth_TOOL_ID.cpp"
```

## 7. Verify output and cleanup

The independently retained packaged-native reference for this exact invocation has:

- stdout size: 34,496 bytes;
- stdout SHA-256: `04dcbbcca26e90b9200605c874f3eda0e2796a4de351bab678c3c0cc1e0272e7`;
- empty stderr.

Check each selected execution rather than trusting the agent's prose:

```bash
wc -c "$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin" \
      "$CONNECTION/build/application-output/INVOCATION_ID.stderr.bin"
sha256sum "$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin"
test ! -s "$CONNECTION/build/application-output/INVOCATION_ID.stderr.bin"
printf '%s  %s\n' \
  04dcbbcca26e90b9200605c874f3eda0e2796a4de351bab678c3c0cc1e0272e7 \
  "$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin" \
  | sha256sum -c -
```

The qualified retained stdout files matched that reference byte-for-byte. Equality supports preserved visible output but does not prove total noninterference. Pin process status, independent application status (which may be unknown), producer completion, capture status, and scientific correctness remain separate.

Finally confirm `cleanup.json` reports `container_absent: true`. If needed, use its exact container name with a read-only inspection (`docker inspect NAME` should fail because the owned container is absent). Do not remove unrelated containers.
