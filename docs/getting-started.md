# Getting started

Install Linux/amd64 Docker, Python 3.10 or later, and GNU Make. Docker image
construction needs network access for pinned Ubuntu dependencies; runtime
containers run without network access. Detached Docker access must work from a
new session, not merely an interactive terminal.

Download version `1.0.0-core` from the version DOI
[`10.5281/zenodo.24290975`](https://doi.org/10.5281/zenodo.24290975) after the
record is published. Verify
`edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54`
for `stapin-pinsight-research-artifact-1.0.0-core.tar.gz`, extract it, and set:

```sh
export ARTIFACT_DIR=/absolute/path/to/extracted/stapin-pinsight-research-artifact-1.0.0-core
```

The artifact is independently usable. This repository only provides convenient
delegating Make targets:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" check
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check
```

`check` verifies the artifact layout. `eval.build` and `eval.run-all` build and
run the four agent-free STAPIN demonstrations. `core.build` builds the separate
native-only Core image; `core.check` performs real MCP initialization,
discovery, dynamic compilation, Pin execution, structured-result validation,
output comparison, end-session, and cleanup.

For an optional investigation, create a fresh target and output root, then use
`core.prepare` and `core.mcp` as documented in [core-edition.md](core-edition.md).
Registration is not proof of initialization or tool discovery: confirm the
eight Core tools in the client and preserve the investigation transcript.
