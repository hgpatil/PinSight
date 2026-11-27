# Troubleshooting

| Symptom | Probable cause | Diagnostic | Appropriate recovery |
|---|---|---|---|
| Artifact missing or incompatible | Missing/wrong `ARTIFACT_DIR` | `test -f "$ARTIFACT_DIR/SHA256SUMS"` | Download the versioned Zenodo artifact, verify its published checksum, and point to the extracted `release` directory—not the archive or companion repo. |
| State belongs to another artifact | Wrong/reused runtime directory | Inspect `ARTIFACT_RUNTIME_DIR/state/artifact-binding.json` | Use a fresh external runtime directory; do not delete evidence from a failed run. |
| Registered MCP command cannot find image/state | Nondefault runtime path omitted from generated registration | Inspect the registered command | Add `ARTIFACT_RUNTIME_DIR=/absolute/path` to the quiet-Make command. |
| Foreground Docker works; MCP startup fails | Interactive authorization does not cover a new-session subprocess with no password input | Run the complete Python detached preflight in `getting-started.md` | Stop before agent use; ask the administrator for an approved policy. Do not assume `sudo -v` is sufficient. |
| `sudo-rs` still requests/denies detached auth | Host sudo implementation/policy | Record `sudo --version`; compare foreground access with the Python `start_new_session=True`, `stdin=DEVNULL` test | Administrator decision required. A temporary Docker-specific authorization used in the reproduced example was removed and is not a standard recommendation. |
| Two short connection directories, exit 1, no scientific evidence | MCP container never started | Read `launch.json`, `server.stderr`, `cleanup.json` | Treat as deployment/authentication failure. Fix access before a new authorized attempt; do not call it an investigation failure. |
| Shell fallback says output is read-only | Agent/client read-only sandbox blocks host output | `test -w "$OUTPUT_DIR"`; inspect client sandbox | Use the intended MCP server with its narrow writable mount. Do not broadly disable sandboxing. |
| MCP stdout parse error | Make/diagnostic chatter contaminated stdout | Confirm command uses `--no-print-directory --silent`; diagnostics belong on stderr | Use the printed quiet-Make form; do not wrap it with noisy shell output. |
| Client unexpectedly auto-approves | Permission-mode transition | Check the visible mode and transcript before next call | Stop or return to the intended mode. Avoid menu choices that switch to Auto. Tool preapproval is not argument review. |
| Generated C++ fails to compile | Agent-authored code/API ambiguity | Inspect compiler error and retained `synth_*.cpp` | Repair within the same authorized session; preserve the first failure. Do not change the artifact. |
| Missing/malformed/ambiguous result | Tool did not follow RC10 result contract | Inspect result, producer-status and completion files | Emit exactly one newline-terminated JSON object through `pinsight_result_stream`; no stdout JSON fallback. |
| Pin returns zero but answer is unsupported | Process status is not scientific validation | Inspect result validity, completion, source, counts and oracle | Verify what was instrumented and compare independently. Application status may remain unknown. |
| `end_session` succeeds but launcher exits 143 | Client closed connection and launcher handled SIGTERM | Inspect `cleanup.json` and container absence | Report logical session success separately from signal-based launcher cleanup. A leak is a blocker; exit 143 alone is not. |
| Docker tag says `rc8-working` | Stale convenience tag | Inspect immutable ID and OCI version label | Trust the recorded image SHA and RC10 label, not the tag. Do not retag to manufacture provenance. |

Separate deployment failures (paths, Docker, MCP startup) from instrumentation failures (compile/result contract) and scientific failures (unsupported or incorrect observations). Preserve first outcomes in each category.
