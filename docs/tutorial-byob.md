# Interactive tutorial: Bring Your Own Binary

Complete `make preflight.live` and `core.build` first. This example supplies a
function signature and object layout to the agent but does not supply source.
Core discovers binary symbols; it does not recover source types or layouts.

## Build and admit the target

```sh
export ARTIFACT_DIR=/absolute/path/to/stapin-pinsight-research-artifact-1.0.0-core
export WORK="$PWD/byob-core-$(date -u +%Y%m%dT%H%M%SZ)"
test ! -e "$WORK" || { echo "workspace exists: $WORK" >&2; exit 2; }
mkdir -p "$WORK"/{source,target,output,agent,evidence,codex-home}
chmod 755 "$WORK/target"; chmod 775 "$WORK/output" "$ARTIFACT_DIR/runtime/core"
chmod 700 "$WORK/agent" "$WORK/evidence" "$WORK/codex-home"
cp "$ARTIFACT_DIR/shared-inputs/byob-example.cpp" "$WORK/source/example.cpp"
g++ -std=c++17 -O0 -g -fno-inline "$WORK/source/example.cpp" -o "$WORK/target/transform_fixture"
chmod 555 "$WORK/target/transform_fixture"
"$WORK/target/transform_fixture" > "$WORK/evidence/native.stdout" 2> "$WORK/evidence/native.stderr"
sha256sum "$WORK/target/transform_fixture" > "$WORK/evidence/target.sha256"
```

Keep `$WORK/source` outside the read-only target mount and do not expose it to
the agent workspace.

## Prepare and register Core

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

Confirm all eight tools in the initialized session. Choose individual approval
or the bounded five-tool mode documented in
[the LULESH tutorial](tutorial-lulesh.md#3-choose-approval-mode).

## Answer-free prompt and launch

Write `$WORK/agent/INVESTIGATION.md`:

```markdown
# User-supplied transform binary

Use the configured PinSight Core MCP server directly.
Target: `/pinsight/input/transform_fixture`
Arguments: none
Working directory: `/pinsight/input`

During execution, how many times is transform(const Item *, int) entered?
Recover the signed 32-bit integer stored at offset zero of each non-null Item
pointer and determine whether the integer factor remains constant.

Developer-supplied facts: the signature above, System V x86-64 ABI, and the
object-layout fact that the requested integer is at offset zero. Application
source is not supplied. Start a session, use explore_binary, author complete
native Intel Pin C++, and use synthesize_tool. Use PIN_SafeCopy and report entry
count, ordered successfully read values, factor values, and read accounting.
Cross-check with count_calls. Retain source/results/output/status evidence and
end the session. Do not use STAPIN.
```

```sh
command codex --no-daemon --no-alt-screen --strict-config \
  --sandbox read-only --ask-for-approval on-request -C "$WORK/agent"
```

## Verify and clean up

Choose the connection by receipt identity, then inspect generated source,
structured result, positive completion, safe-read accounting, captured output,
and cleanup. Compare the selected invocation with the native reference:

```sh
export CONNECTION="$WORK/output/connections/CONNECTION_ID_FROM_RECEIPTS"
cmp "$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin" \
    "$WORK/evidence/native.stdout"
test ! -s "$CONNECTION/build/application-output/INVOCATION_ID.stderr.bin"
sha256sum -c "$WORK/evidence/target.sha256"
```

Exploration, synthesis, and cross-checking can execute the application more
than once. Do not use a side-effecting target without a suitable disposable
environment. Require `container_absent=true`, then remove only the isolated
credential copy:

```sh
rm -f "$CODEX_HOME/auth.json"; test ! -e "$CODEX_HOME/auth.json"; unset CODEX_HOME
```
