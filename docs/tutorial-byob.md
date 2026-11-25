# Tutorial: Bring Your Own Binary

This complete **source-not-supplied** demonstration builds a debuggable application while keeping its source and expected output outside the agent workspace. The agent receives only the executable. This is functional separation, not a claim of strict agent blindness.

## 1. Establish every directory

Start in the companion repository after completing [Getting started](getting-started.md):

```bash
export PINSIGHT_REPO="$PWD"
export ARTIFACT_DIR=/absolute/path/to/extracted/release
export ARTIFACT_RUNTIME_DIR=/absolute/path/to/external/runtime
export INVESTIGATION_PARENT="$PWD/pinsight-investigations"
mkdir -p "$INVESTIGATION_PARENT"
export BYOB_ROOT="$(mktemp -d "$INVESTIGATION_PARENT/byob.XXXXXX")"
export SOURCE_DIR="$BYOB_ROOT/source"
export TARGET_DIR="$BYOB_ROOT/target"
export OUTPUT_DIR="$BYOB_ROOT/output"
export AGENT_WORKSPACE="$BYOB_ROOT/agent-workspace"
export NATIVE_DIR="$BYOB_ROOT/native-reference"
export CODEX_HOME="$BYOB_ROOT/codex-home"

mkdir -p "$ARTIFACT_RUNTIME_DIR" "$SOURCE_DIR" "$TARGET_DIR" \
  "$OUTPUT_DIR" "$AGENT_WORKSPACE" "$NATIVE_DIR" "$CODEX_HOME"
chmod 700 "$CODEX_HOME"
```

`SOURCE_DIR` and `NATIVE_DIR` are outside the agent workspace and target mount. `TARGET_DIR` contains only target inputs. `OUTPUT_DIR` receives PinSight evidence.

## 2. Build and independently run the target

Create the exact example source:

```bash
cat > "$SOURCE_DIR/example.cpp" <<'CPP'
#include <cstdio>

struct Item {
    int value;
};

__attribute__((noinline))
int transform(const Item *item, int factor) {
    int adjusted = item->value * factor;
    return adjusted;
}

int main() {
    Item items[] = {{3}, {5}, {8}, {13}};
    for (const auto &item : items)
        std::printf("%d\n", transform(&item, 7));
}
CPP
```

Compile with DWARF information, retain a native reference, and hash the target:

```bash
g++ -std=c++17 -O0 -g -fno-inline \
  "$SOURCE_DIR/example.cpp" -o "$TARGET_DIR/example"
"$TARGET_DIR/example" > "$NATIVE_DIR/example.stdout" \
  2> "$NATIVE_DIR/example.stderr"
sha256sum "$TARGET_DIR/example" | tee "$NATIVE_DIR/example.sha256"
wc -c "$NATIVE_DIR/example.stdout" "$NATIVE_DIR/example.stderr"
sed -n '1,10p' "$NATIVE_DIR/example.stdout"
```

`-g` provides DWARF names, types, and locations for STAPIN. `-O0` and `-fno-inline` make the example easier to interpret; optimized or stripped programs have additional limitations. The reproduced executable SHA-256 was `80ae4834f5fb93f5b685d0c970f8ed7c55d155fefc4585f4e4e7e2303220cd95`. A fresh compiler build can legitimately differ, so record rather than force that hash. Native stdout should contain `21`, `35`, `56`, and `91`; native stderr should be empty.

## 3. Prepare the MCP connection

First run the real detached Docker test in [Getting started §3](getting-started.md#3-test-detached-docker-access-before-using-mcp). It must pass in the same direct-Docker or sudo mode used below.

```bash
cd "$PINSIGHT_REPO"
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" \
  TARGET_DIR="$TARGET_DIR" OUTPUT_DIR="$OUTPUT_DIR" mcp.prepare
python3 -m json.tool "$OUTPUT_DIR/.pinsight-mcp/connection.json" | sed -n '1,120p'
```

Append `SUDO=1` to `mcp.prepare` only when the sudo detached test passed. The printed registration command must include `ARTIFACT_RUNTIME_DIR` when it is nondefault; add the absolute value to the client configuration below if the generator omitted it.

## 4. Configure an isolated Codex client

The qualified noninteractive path used Codex CLI 0.169.0. Do not overwrite an existing Codex configuration. Authenticate this isolated `CODEX_HOME` with the client-supported login flow before the investigation:

```bash
CODEX_HOME="$CODEX_HOME" codex login
```

If policy instead permits a temporary copy of an existing credential file, copy only that file into this owner-only directory, set mode `0600`, never place it in evidence, and remove it afterward.

Create the isolated four-tool configuration:

```bash
cat > "$CODEX_HOME/config.toml" <<EOF
approval_policy = "on-request"
approvals_reviewer = "user"
sandbox_mode = "read-only"

[mcp_servers.pinsight]
command = "/usr/bin/make"
args = ["--no-print-directory", "--silent", "-C", "$PINSIGHT_REPO",
        "ARTIFACT_DIR=$ARTIFACT_DIR",
        "ARTIFACT_RUNTIME_DIR=$ARTIFACT_RUNTIME_DIR",
        "MCP_CONFIG=$OUTPUT_DIR/.pinsight-mcp/connection.json", "mcp"]
default_tools_approval_mode = "prompt"
enabled_tools = ["start_session", "explore_program", "synthesize_tool", "end_session"]

[mcp_servers.pinsight.tools.start_session]
approval_mode = "approve"
[mcp_servers.pinsight.tools.explore_program]
approval_mode = "approve"
[mcp_servers.pinsight.tools.synthesize_tool]
approval_mode = "approve"
[mcp_servers.pinsight.tools.end_session]
approval_mode = "approve"
EOF

chmod 600 "$CODEX_HOME/config.toml"
CODEX_HOME="$CODEX_HOME" codex mcp list
```

Confirm the intended PinSight server and four tools. Tool-level preapproval covers every accepted argument of each tool. In particular, `synthesize_tool` compiles and executes agent-authored instrumentation inside the verified container. This is not argument-by-argument review or an adversarial sandbox.

`codex mcp list` confirms that the server registration was parsed; it does **not** prove that the server initialized or that the four tools were discovered. During the actual investigation, verify successful PinSight calls in the client chronology and match them to `launch.json`, generated build evidence, and `cleanup.json`. A registration-only listing is not a functional MCP test.

## 5. Create the answer-free investigation

The agent prompt contains neither source nor expected values:

```bash
cat > "$AGENT_WORKSPACE/INVESTIGATION.md" <<'EOF'
You are the investigation agent in this session. Use the configured PinSight MCP tools directly; do not start another agent or relay.

Analyze `/pinsight/input/example`, with no arguments and working directory `/pinsight/input`.

Question: How many times is `transform` entered? For each call in execution order, what is the integer value referenced by its `item` argument, and does its `factor` argument remain constant?

Use runtime evidence. You may explore source semantics and synthesize instrumentation. Generated C++ must write exactly one newline-terminated JSON object through `pinsight_result_stream`; do not use target stdout as the structured result channel. Preserve generated source, compiler evidence, structured results, captured output, and cleanup evidence. Report Pin process status separately from independent application status, which may be unknown. End the PinSight session before finishing.
EOF
```

## 6. Run the qualified noninteractive workflow

Capture stdout, stderr, elapsed time, and the actual process status without a pipeline:

```bash
cd "$AGENT_WORKSPACE"
started=$(date +%s)
set +e
CODEX_HOME="$CODEX_HOME" codex -a on-request -s read-only exec \
  --strict-config --skip-git-repo-check --ephemeral --json \
  < INVESTIGATION.md \
  > codex-investigation.jsonl \
  2> codex-investigation.stderr
codex_status=$?
set -e
elapsed=$(( $(date +%s) - started ))
printf 'CODEX_EXIT=%s\nELAPSED_SECONDS=%s\n' "$codex_status" "$elapsed" \
  | tee codex-investigation.status
```

Extract compact final-answer text without printing the complete JSONL transcript:

```bash
python3 - <<'PY'
import json
from pathlib import Path

for line in Path("codex-investigation.jsonl").read_text(errors="replace").splitlines():
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        continue
    text = event.get("text") or event.get("item", {}).get("text")
    if text and event.get("type") in {"item.completed", "turn.completed"}:
        print(text)
PY
```

Do not run another paid session just to reproduce the documented answer; inspect evidence from the authorized run.

### Interactive alternative

An interactive client can use on-request permissions and let the user approve intended calls. This BYOB path was not fully qualified, and permission behavior is version-dependent. Confirm the visible mode before each operation and do not use blanket bypass. Interactive Docker authentication still does not establish detached MCP Docker authorization.

## 7. What the agent does

The reproduced investigation followed this chronology:

1. `start_session` selected `/pinsight/input/example`, no arguments, and cwd `/pinsight/input`.
2. `explore_program` used STAPIN to discover `item` (pointer, eight bytes), `factor` (integer, four bytes), and local `adjusted` (integer, four bytes).
3. Member-name enumeration returned no children. The agent reasoned from disassembly and the routine prologue; it did not recover `Item::value` semantically.
4. `synthesize_tool` submitted native Pin entry instrumentation, used `PIN_SafeCopy` to read four bytes at offset zero, and recorded factor and thread ID.
5. PinSight compiled and executed the tool, which emitted exactly one structured result through `pinsight_result_stream`.
6. `end_session` ended the logical session; launcher cleanup separately removed its owned container.

The retained generated code included:

```cpp
row.bytes = PIN_SafeCopy(&row.member,
                         reinterpret_cast<const VOID*>(item),
                         sizeof(row.member));
RTN_InsertCall(rtn, IPOINT_BEFORE, AFUNPTR(Observe),
               IARG_THREAD_ID,
               IARG_FUNCARG_ENTRYPOINT_VALUE, 0,
               IARG_FUNCARG_ENTRYPOINT_VALUE, 1,
               IARG_END);
pinsight_result_stream << json << std::endl;
```

This combines STAPIN semantic discovery with native Pin runtime observation; it is not full source-level member recovery.

## 8. Verify your run

The reproduced example observed:

| Call | integer at `item + 0` | `factor` | safely read | thread |
|---:|---:|---:|---:|---:|
| 1 | 3 | 7 | 4 bytes | 0 |
| 2 | 5 | 7 | 4 bytes | 0 |
| 3 | 8 | 7 | 4 bytes | 0 |
| 4 | 13 | 7 | 4 bytes | 0 |

Those are reproduced observations, not a substitute for checking a new run. Five application executions during the reproduced exploration/synthesis sequence each had stdout identical to the native reference and empty stderr. Multiple operations can rerun an application; avoid side-effecting targets unless repetition is safe.

Use [Understanding results](understanding-results.md) to identify the intended connection by launch receipt, target path, transcript timing, and cleanup receipt. Then inspect the associated generated `synth_*.cpp`, compiled `libsynth_*.so`, invocation-specific result and completion files, and captured output. Compare a selected invocation:

```bash
cmp -- "$NATIVE_DIR/example.stdout" /absolute/connection/build/application-output/INVOCATION_ID.stdout.bin
test ! -s /absolute/connection/build/application-output/INVOCATION_ID.stderr.bin
sha256sum "$TARGET_DIR/example"
```

The reproduced `end_session` succeeded. The outer launcher later received SIGTERM (exit 143) and still confirmed container absence; logical session completion is distinct from normal launcher exit.

## 9. Remove temporary credentials

After preserving noncredential evidence, log out of or remove isolated authentication using the client-supported procedure. If you copied a credential file temporarily, delete that copy and verify it is absent. Never archive `CODEX_HOME`, tokens, or account state with investigation evidence.
