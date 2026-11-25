# Understanding PinSight results

Each prepared output directory has this shape:

```text
output/
  .pinsight-mcp/
    connection.json
  connections/<connection-id>/
    launch.json
    cleanup.json
    server.stderr
    build/
      pinsight_gen/
        explore_*.cpp
        libexplore_*.so
        synth_*.cpp
        libsynth_*.so
      results/
        <invocation-id>.result.json
        <invocation-id>.producer-status   # optional failure/diagnostic sidecar
        <invocation-id>.complete
      application-output/
        <invocation-id>.stdout.bin
        <invocation-id>.stderr.bin
```

`connection.json` binds artifact identity, immutable image, target directory, output directory and Docker mode. `launch.json` records the exact owned container command. `cleanup.json` records launcher termination and whether that container is absent.

Generated `.cpp` files show what the agent asked Pin to observe; `.so` files prove compilation, not correctness. A result JSON is accepted only when it is fresh, schema-valid, within limits, unambiguous, and paired with positive producer completion (`.complete`; a producer-status sidecar is used where the implementation needs separate diagnostic state). Generated tools must write exactly one newline-terminated JSON object through `pinsight_result_stream`. Application stdout is never treated as structured scientific JSON.

Execution metadata keeps these facts separate:

- Pin launcher return code;
- independent application status, which can be unknown;
- capture completeness/truncation;
- result validity and producer completion;
- cleanup failure/container absence.

Process exit zero alone does not prove the scientific answer. Inspect the generated source, structured observations, sample accounting and an independent oracle. Output equality is useful evidence that visible output was preserved, but it does not prove total noninterference.

## Compact inspection

Do not assume the lexically latest connection belongs to the investigation of interest. First list candidates, then match one against the agent transcript timing, image and target/output paths in `launch.json`, and termination/container state in `cleanup.json`:

```bash
export OUTPUT=/absolute/path/to/output
find "$OUTPUT/connections" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort
export CONNECTION="$OUTPUT/connections/CONNECTION_ID_CONFIRMED_FROM_RECEIPTS"

python3 -m json.tool "$OUTPUT/.pinsight-mcp/connection.json"
python3 -m json.tool "$CONNECTION/launch.json"
python3 -m json.tool "$CONNECTION/cleanup.json"

find "$CONNECTION/build/pinsight_gen" -maxdepth 1 -type f \
  -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/results" -maxdepth 1 -type f \
  -printf '%f %s bytes\n' | sort
find "$CONNECTION/build/application-output" -maxdepth 1 -type f \
  -printf '%f %s bytes\n' | sort

sha256sum "$CONNECTION"/build/pinsight_gen/* \
           "$CONNECTION"/build/results/* \
           "$CONNECTION"/build/application-output/*
```

Pretty-print only the specific result of interest rather than dumping a full JSONL agent transcript:

```bash
python3 -m json.tool "$CONNECTION/build/results/INVOCATION_ID.result.json" | less
sed -n '1,240p' "$CONNECTION/build/pinsight_gen/synth_TOOL_ID.cpp"
cmp "$CONNECTION/build/application-output/INVOCATION_ID.stdout.bin" expected.stdout
```

Use the invocation ID in MCP execution metadata to associate exactly one result, completion marker, stdout, and stderr file. Use the tool ID to associate submitted/generated source and compiled Pintool. Multiple exploration and synthesis calls can execute the target multiple times; do not combine observations across invocations without saying so.

In an unambiguous workflow that created exactly one connection, an automatic selection is merely a convenience:

```bash
test "$(find "$OUTPUT/connections" -mindepth 1 -maxdepth 1 -type d | wc -l)" -eq 1
export CONNECTION="$(find "$OUTPUT/connections" -mindepth 1 -maxdepth 1 -type d -print)"
```

Do not use that shortcut after retries or multiple agent sessions.
