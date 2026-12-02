# PinSight Core edition

PinSight Core is the native-Intel-Pin interactive edition. It provides binary
image and routine discovery plus task-specific native Pintool synthesis. It
does not provide STAPIN source-level semantics. A separate, binary-only STAPIN
evaluation reproduces four selected scientific demonstrations without a coding
agent.

Version `1.0.0-core` has DOI
[`10.5281/zenodo.24290975`](https://doi.org/10.5281/zenodo.24290975). Download
the published archive and verify
`edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54`
for `stapin-pinsight-research-artifact-1.0.0-core.tar.gz`, extract it, and set
`ARTIFACT_DIR` to its root. The artifact publication date is `2026-11-30`.

The deterministic path needs Docker but no model account:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check
```

For an optional Codex investigation, create fresh target and output directories
with the ownership and permissions described by the artifact's
`docs/DEPLOYMENT.md`, then run:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" \
  TARGET_DIR="$TARGET_DIR" OUTPUT_DIR="$OUTPUT_DIR" core.prepare
make ARTIFACT_DIR="$ARTIFACT_DIR" \
  MCP_CONFIG="$OUTPUT_DIR/.pinsight-mcp/connection.json" core.mcp
```

The second command is the quiet MCP stdio launcher used in Codex registration.
Registration alone does not prove server initialization or tool discovery; the
client and its transcript must show the eight Core operations. Tool
preapproval authorizes accepted arguments and is not per-argument review or an
adversarial containment guarantee.

Two approval experiences are documented in the
[LULESH tutorial](tutorial-lulesh.md#3-choose-approval-mode): individual
on-request approval for unfamiliar investigations, and an explicit opt-in
five-tool configuration for the tutorial. The bounded configuration approves
only `start_session`, `explore_binary`, `count_calls`, `synthesize_tool`, and
`end_session`. It does not approve shell access or disable the read-only
sandbox.

See the artifact's `START_HERE.md` and its three tutorials for the complete
workflow, evidence inspection, repeated-execution warning, and limitations.
