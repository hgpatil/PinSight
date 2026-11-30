# Interactive tutorial: LULESH routine-entry profile

This tutorial starts from an extracted `1.0.0-core` artifact and a completed
`make core.build`. It asks Codex to discover native routines, author a custom
Pintool, compile and execute it, and retain structured evidence. It does not
use STAPIN source semantics.

## 1. Prepare fresh directories and target

Set absolute paths. Refuse an existing workspace so earlier evidence is never
silently reused:

```sh
export ARTIFACT_DIR=/absolute/path/to/stapin-pinsight-research-artifact-1.0.0-core
export WORK="$PWD/lulesh-core-$(date -u +%Y%m%dT%H%M%SZ)"
test ! -e "$WORK" || { echo "workspace exists: $WORK" >&2; exit 2; }
mkdir -p "$WORK"/{target,output,agent,evidence,codex-home}
mkdir -p "$ARTIFACT_DIR/runtime/core"
chmod 755 "$WORK/target"
chmod 775 "$WORK/output" "$ARTIFACT_DIR/runtime/core"
chmod 700 "$WORK/agent" "$WORK/evidence" "$WORK/codex-home"
```

Extract the tested workload binary from the evaluation image without running
the workload:

```sh
export EVAL_IMAGE="$(cat "$ARTIFACT_DIR/runtime/evaluation/state/image.iid")"
export EXTRACT_CONTAINER="pinsight-lulesh-extract-$$"
docker create --name "$EXTRACT_CONTAINER" "$EVAL_IMAGE" >/dev/null
docker cp "$EXTRACT_CONTAINER:/opt/workloads/bin/lulesh2.0" "$WORK/target/lulesh2.0"
docker rm "$EXTRACT_CONTAINER" >/dev/null
chmod 555 "$WORK/target/lulesh2.0"
printf '%s  %s\n' \
  0f9b6cb1e95d305efe6e66ff420f8d4d4890e6c1b741ec5107994ca4a965a2b1 \
  "$WORK/target/lulesh2.0" | sha256sum --check --strict
```

The target mount is read-only. The host launcher must own and traverse the
target/output roots; the launcher creates a unique per-connection directory
writable by the unprivileged container identity. Do not use blanket `0777` on
the workspace.

## 2. Prepare and register Core

Bind the image, target, and output to a connection:

```sh
ARTIFACT_RUNTIME_DIR="$ARTIFACT_DIR/runtime/core" \
python3 "$ARTIFACT_DIR/pinsight-core/scripts/mcp_launcher.py" prepare \
  --target-dir "$WORK/target" --output-dir "$WORK/output"
```

Use an isolated Codex configuration without overwriting the primary one:

```sh
export PRIMARY_CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
export CODEX_HOME="$WORK/codex-home"
test -f "$PRIMARY_CODEX_HOME/auth.json" || { echo 'Codex authentication is required' >&2; exit 2; }
install -m 600 "$PRIMARY_CODEX_HOME/auth.json" "$CODEX_HOME/auth.json"

codex mcp add pinsight \
  --env ARTIFACT_RUNTIME_DIR="$ARTIFACT_DIR/runtime/core" \
  -- python3 "$ARTIFACT_DIR/pinsight-core/scripts/mcp_launcher.py" \
  serve --config "$WORK/output/.pinsight-mcp/connection.json"
codex mcp list
```

`codex mcp list` confirms registration, not server initialization. In the
session, confirm that `start_session`, `explore_binary`, `count_calls`,
`count_instructions`, `capture_register`, `trace_memory`, `synthesize_tool`,
and `end_session` are actually available. Preserve the transcript as evidence.

## 3. Choose approval mode

For an unfamiliar investigation, keep individual approval prompts:

```sh
command codex --no-daemon --no-alt-screen \
  --sandbox read-only --ask-for-approval on-request -C "$WORK/agent"
```

For an explicit, tutorial-only streamlined mode, Codex CLI 0.172.0 accepts the
following keys under the existing `[mcp_servers.pinsight]` table in
`$CODEX_HOME/config.toml` (place them before any child table such as
`[mcp_servers.pinsight.env]`):

```toml
default_tools_approval_mode = "prompt"
enabled_tools = ["start_session", "explore_binary", "count_calls", "synthesize_tool", "end_session"]

[mcp_servers.pinsight.tools.start_session]
approval_mode = "approve"
[mcp_servers.pinsight.tools.explore_binary]
approval_mode = "approve"
[mcp_servers.pinsight.tools.count_calls]
approval_mode = "approve"
[mcp_servers.pinsight.tools.synthesize_tool]
approval_mode = "approve"
[mcp_servers.pinsight.tools.end_session]
approval_mode = "approve"
```

Run `codex --strict-config --no-daemon --no-alt-screen --sandbox read-only
--ask-for-approval on-request -C "$WORK/agent"` so unsupported configuration
fails visibly. This configuration was qualified for the five listed MCP tools.
Tool-level preapproval covers subsequent accepted arguments; it is not
argument-by-argument review or adversarial containment. It does not approve
shell access, disable the read-only sandbox, or create a permanent global
policy.

## 4. Create the answer-free prompt

Write `$WORK/agent/INVESTIGATION.md`:

```markdown
# LULESH routine-entry investigation

Use the configured PinSight Core MCP server directly.

Target: `/pinsight/input/lulesh2.0`
Arguments: `-s 3 -i 2`
Working directory: `/pinsight/input`

Among routine-entry events for routines enumerated in the main executable,
which ten routine identities have the largest counts? Report each identity and
count, the total observed main-image routine-entry population, and the fraction
represented by the top ten. Coalesce aliases at one runtime address. Rank by
count descending and break ties by image-relative offset ascending. This is
entry frequency, not elapsed-time hotness.

Start a session. Use explore_binary. Author complete task-specific native Intel
Pin C++ and submit it through synthesize_tool; do not call a fixed counter ten
times. Cross-check at least one selected routine with count_calls. Return one
newline-terminated JSON object through pinsight_result_stream with a `routines`
array containing runtime_address, image_offset, identity and count, plus
reported_total, reported_top_ten_total and reported_top_ten_fraction. Retain
source, tool, result, output and cleanup evidence. End the session and qualify
unsupported conclusions. Do not use STAPIN.
```

Start Codex with either mode above, then paste the content of
`INVESTIGATION.md`. OpenMP scheduling and thread configuration can change
routine-entry counts. Do not require equality with a historical run unless the
relevant environment and thread conditions are controlled.

## 5. Inspect and independently recompute

Identify the correct connection from the session timing, target path in
`launch.json`, and `cleanup.json`; do not blindly select the latest after
retries:

```sh
find "$WORK/output/connections" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort
export CONNECTION="$WORK/output/connections/CONNECTION_ID_FROM_RECEIPTS"
python3 -m json.tool "$CONNECTION/launch.json"
python3 -m json.tool "$CONNECTION/cleanup.json"
find "$CONNECTION/build/pinsight_gen" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/results" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/application-output" -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
```

After choosing the synthesis result, recompute its aggregates independently:

```sh
export RESULT="$CONNECTION/build/results/INVOCATION_ID.result.json"
python3 - "$RESULT" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
rows = r["routines"]
key = lambda x: (-int(x["count"]), int(str(x["image_offset"]), 0))
ranked = sorted(rows, key=key)
total = sum(int(x["count"]) for x in rows)
top = sum(int(x["count"]) for x in ranked[:10])
fraction = top / total if total else 0.0
print(json.dumps({"distinct_rows": len(rows), "total": total,
                  "top_ten_total": top, "top_ten_fraction": fraction}, indent=2))
assert total == r["reported_total"]
assert top == r["reported_top_ten_total"]
assert abs(fraction - r["reported_top_ten_fraction"]) < 1e-12
PY
```

Also inspect the generated C++, positive `.complete` marker, application
stdout/stderr, sample accounting, and independently verifiable LULESH output
fields. Aggregate agreement alone does not prove complete instrumentation
correctness.

## 6. Cleanup and credential hygiene

`end_session` is the logical session close. Client shutdown may terminate the
launcher with SIGTERM and exit 143; report that separately from logical
success. Require `container_absent=true` in `cleanup.json`, then check only
owned PinSight containers:

```sh
docker ps -a --filter 'name=pinsight-mcp-'
rm -f "$CODEX_HOME/auth.json"
test ! -e "$CODEX_HOME/auth.json"
unset CODEX_HOME
```

Do not remove the primary Codex credential. Preserve the agent prompt,
transcript, generated source, structured results, output, and receipts in the
private evidence directory as appropriate.
