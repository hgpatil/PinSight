# Getting started

The operational sequence is: prerequisites and preflight; download and verify;
build and validate the four binary-only STAPIN demonstrations; build and check
the independent Core environment; run optional interactive tutorials; inspect
evidence and qualification scope.

Install Linux/amd64 Docker, Python 3.10 or later, GNU Make, `jq`, `curl`,
`sha256sum`, and `tar`, then run:

```sh
make preflight
make preflight.live  # additionally checks the optional Codex CLI
```

Docker image construction needs network access for pinned Ubuntu dependencies;
runtime containers run without network access. Detached Docker access must work
from a new session, not merely an interactive terminal. The checker never
invokes sudo or changes host policy. Ordinary noninteractive Docker access is
the supported path. Docker-group membership is normally root-equivalent and
requires administrator approval; a fresh login may be required after an
approved membership change. Rootless Docker has not been qualified.

Download version `1.0.0-core` from the version DOI
[`10.5281/zenodo.24290975`](https://doi.org/10.5281/zenodo.24290975), or use
the published archive URL directly:

```sh
export ARCHIVE=stapin-pinsight-research-artifact-1.0.0-core.tar.gz
curl -fL "https://zenodo.org/records/24290975/files/$ARCHIVE?download=1" -o "$ARCHIVE"
```

Verify
`edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54`
for `stapin-pinsight-research-artifact-1.0.0-core.tar.gz`, extract it, and set:

```sh
export ARTIFACT_DIR=/absolute/path/to/extracted/stapin-pinsight-research-artifact-1.0.0-core
```

The artifact is independently usable. This repository only provides convenient
delegating Make targets:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" check
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check.concise
```

`check` verifies the artifact layout. `eval.build` and `eval.run-all` build and
run the four agent-free STAPIN demonstrations. `core.build` builds the separate
native-only Core image; `core.check` performs real MCP initialization,
discovery, dynamic compilation, Pin execution, structured-result validation,
output comparison, end-session, and cleanup.

The recommended `.concise` forms retain full logs while printing progress,
elapsed time, and validated summaries. Their qualification in this repository
is offline. The ordinary `eval.build`, `eval.run-all`, `core.build`, and
`core.check` targets remain available for troubleshooting or immediate full
output. See [evaluation.md](evaluation.md). The four scientific demonstrations
are LULESH, xz, POV-Ray WT1, and POV-Ray WT4 C+. Workload validator PASS is
distinct from formal no-mount POV-Ray container finalization.

For an optional investigation, create a fresh target and output root, then use
`core.prepare` and `core.mcp` as documented in [core-edition.md](core-edition.md).
Registration is not proof of initialization or tool discovery: confirm the
eight Core tools in the client and preserve the investigation transcript.
Proceed through [LULESH](tutorial-lulesh.md), [xz](tutorial-xz.md), or
[BYOB](tutorial-byob.md), then use
[Understanding Results](understanding-results.md) to verify generated source,
structured completion, application output, status separation, and cleanup.
