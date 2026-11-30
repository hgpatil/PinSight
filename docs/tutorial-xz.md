# Interactive tutorial: packaged xz invariant

Complete `make preflight.live`, `eval.build`, and `core.build` first. This
tutorial uses a fresh workspace and the exact package interfaces.

## Prepare the target

```sh
export ARTIFACT_DIR=/absolute/path/to/stapin-pinsight-research-artifact-1.0.0-core
export WORK="$PWD/xz-core-$(date -u +%Y%m%dT%H%M%SZ)"
test ! -e "$WORK" || { echo "workspace exists: $WORK" >&2; exit 2; }
mkdir -p "$WORK"/{target,output,agent,evidence,codex-home}
chmod 755 "$WORK/target"; chmod 775 "$WORK/output" "$ARTIFACT_DIR/runtime/core"
chmod 700 "$WORK/agent" "$WORK/evidence" "$WORK/codex-home"

export EVAL_IMAGE="$(cat "$ARTIFACT_DIR/runtime/evaluation/state/image.iid")"
export EXTRACT_CONTAINER="pinsight-xz-extract-$$"
docker create --name "$EXTRACT_CONTAINER" "$EVAL_IMAGE" >/dev/null
docker cp "$EXTRACT_CONTAINER:/opt/public-artifact/bin/xz" "$WORK/target/xz"
docker cp "$EXTRACT_CONTAINER:/opt/public-artifact/inputs/lulesh-source.tar" "$WORK/target/lulesh-source.tar"
docker rm "$EXTRACT_CONTAINER" >/dev/null
chmod 555 "$WORK/target/xz"; chmod 444 "$WORK/target/lulesh-source.tar"
sha256sum "$WORK/target/xz" "$WORK/target/lulesh-source.tar"
```

Prepare and register the launcher:

```sh
ARTIFACT_RUNTIME_DIR="$ARTIFACT_DIR/runtime/core" \
python3 "$ARTIFACT_DIR/pinsight-core/scripts/mcp_launcher.py" prepare \
  --target-dir "$WORK/target" --output-dir "$WORK/output"

export PRIMARY_CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
export CODEX_HOME="$WORK/codex-home"
install -m 600 "$PRIMARY_CODEX_HOME/auth.json" "$CODEX_HOME/auth.json"
codex mcp add pinsight \
  --env ARTIFACT_RUNTIME_DIR="$ARTIFACT_DIR/runtime/core" \
  -- python3 "$ARTIFACT_DIR/pinsight-core/scripts/mcp_launcher.py" \
  serve --config "$WORK/output/.pinsight-mcp/connection.json"
codex mcp list
```

Registration is not initialization. In the client, verify all eight Core tools.
Use individual approval or the explicit five-tool tutorial configuration in
[the LULESH tutorial](tutorial-lulesh.md#3-choose-approval-mode).

## Answer-free prompt and launch

Write this to `$WORK/agent/INVESTIGATION.md`:

```markdown
# Packaged xz invariant

Use the configured PinSight Core MCP server directly.
Target: `/pinsight/input/xz`
Arguments: `-6 -c /pinsight/input/lulesh-source.tar`
Working directory: `/pinsight/input`

How many times is bt_find_func entered, and does its sixth pointer argument
remain constant across all entries? The observation boundary is routine entry;
the sixth argument follows the System V x86-64 ABI. No source parameter name or
expected answer is supplied.

Start a session, confirm the routine with explore_binary, write complete native
Intel Pin C++, and use synthesize_tool to aggregate the full population.
Compare each sixth argument with the first within this execution; do not compare
absolute addresses across executions. Cross-check the count with count_calls.
Retain source, result, completion, compressed stdout/stderr, status and cleanup
evidence. Verify the compressed output is usable. End the session. Do not use
STAPIN or suppress application writes.
```

Launch the verified interactive interface and paste the prompt:

```sh
command codex --no-daemon --no-alt-screen --strict-config \
  --sandbox read-only --ask-for-approval on-request -C "$WORK/agent"
```

## Verify and clean up

Match the correct connection using its `launch.json`, target, and transcript
timing. Inspect generated C++, the selected result and `.complete` marker,
captured compressed stdout/stderr, execution status, and `cleanup.json` as in
[Understanding Results](understanding-results.md). Independently decode the
selected captured stream and compare it with the admitted input:

```sh
export CONNECTION="$WORK/output/connections/CONNECTION_ID_FROM_RECEIPTS"
export CAPTURED="$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin"
xz -dc "$CAPTURED" > "$WORK/evidence/decoded.tar"
cmp "$WORK/evidence/decoded.tar" "$WORK/target/lulesh-source.tar"
```

Historical qualification observed a complete population and within-run
constancy, but those answers do not belong in the prompt. Absolute pointers
must not be compared across runs. Remove only the temporary credential copy:

```sh
rm -f "$CODEX_HOME/auth.json"; test ! -e "$CODEX_HOME/auth.json"; unset CODEX_HOME
```

Require `container_absent=true`; logical `end_session` success is distinct from
a signal-based launcher exit.
