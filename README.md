# PinSight

PinSight lets a coding agent investigate a running native program with Intel Pin and STAPIN. **PinSight is not an LLM.** The agent decides what to ask and what instrumentation to generate; PinSight provides MCP tools for semantic exploration, Pintool compilation, execution, and evidence retention.

## Research artifact

The current PinSight front end is compatible with the STAPIN/PinSight RC10 research artifact.

**Version:** `1.0.0`

The versioned research artifact is available from Zenodo:

`https://doi.org/@ZENODO_VERSION_DOI@`

Download and extract the artifact, then follow the instructions in `release/START_HERE.md`.

**Archive filename:**

`@PUBLIC_ARCHIVE_FILENAME@`

**SHA-256:**

`@PUBLIC_ARCHIVE_SHA256@`

Verify the checksum before extraction. The research artifact is mixed-license
software; consult its `LICENSES_AND_NOTICES.md` before use.

```mermaid
flowchart LR
  subgraph Host
    U[Researcher]
    A[Claude Code or Codex]
    L[Quiet Make launcher]
    O[External output directory]
  end
  subgraph Docker[Network-disabled Docker container]
    M[PinSight MCP server]
    C[C++ compiler]
    P[Intel Pin + generated Pintool]
    S[STAPIN semantic SDK/plugin]
    T[Target executable]
  end
  U -->|question and approvals| A
  A <-->|MCP over stdio| L
  L <-->|protocol-only stdout| M
  M --> S
  M --> C --> P
  P -->|instruments| T
  P -->|structured result| M
  M -->|source, ELF, result, receipts| O
  T -->|captured stdout/stderr| O
  U -->|independent verification| O
```

Intel Pin instruments the target while it runs. STAPIN adds source-aware symbol and expression discovery. PinSight exposes those capabilities over MCP and compiles agent-authored C++ Pintools inside the verified container. The target also runs inside that container; generated code, structured observations, application output, and cleanup receipts remain in a host output directory.

## Quick start

The companion repository is only a front end. Obtain and extract the separately distributed research artifact first.

```bash
export ARTIFACT_DIR=/absolute/path/to/extracted/release
export ARTIFACT_RUNTIME_DIR=/absolute/path/to/external/runtime

make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" check
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" docker.build
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" test
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" results
```

These deterministic tests require no coding-agent account or model credentials. Add `SUDO=1` only when that is the system administrator’s approved Docker access method.

For a live investigation:

```bash
mkdir -p analysis/target analysis/output
make ARTIFACT_DIR="$ARTIFACT_DIR" ARTIFACT_RUNTIME_DIR="$ARTIFACT_RUNTIME_DIR" \
  TARGET_DIR="$PWD/analysis/target" OUTPUT_DIR="$PWD/analysis/output" mcp.prepare
```

Then register the printed quiet-Make MCP command with your agent. If `ARTIFACT_RUNTIME_DIR` is nondefault, confirm it appears in the registered server command; add it explicitly if the current generated command omits it.

## Learn by doing

- [Getting started](docs/getting-started.md): prerequisites and every command’s purpose.
- [Packaged xz tutorial](docs/tutorial-xz.md): ask, observe, and independently verify a qualified investigation.
- [Bring Your Own Binary](docs/tutorial-byob.md): compile a small application, do not supply source to the agent, and inspect the generated Pintool.
- [Understanding results](docs/understanding-results.md): connect an MCP answer to source, ELF, result, output, and cleanup receipts.
- [Troubleshooting](docs/troubleshooting.md): diagnose deployment, permissions, compilation, result, and cleanup failures.
- [Scientific scope](docs/scientific-scope.md): claims and limitations.

## Security, licensing, and citation

Docker access is effectively root-equivalent. Interactive authentication does not necessarily authorize the detached `sudo -n docker ...` calls used by an MCP server. Ask the system administrator for an appropriate local policy; this project does not recommend universal passwordless sudo, Docker-group membership, sandbox bypass, or daemon reconfiguration.

The original companion integration code, tests, and documentation in this
repository are BSD-3-Clause licensed except where a file carries a different
license or notice. This repository does not contain the proprietary PinSight
implementation, executable, embedded templates, Intel Pin, or STAPIN SDK.

The proprietary PinSight components expressly designated by the separate
research artifact are intended to be available under the PinSight Research and
Evaluation License v1.0 after final legal review and explicit adoption. The
proposed policy permits personal, academic,
noncommercial research, and internal nonproduction commercial evaluation without
a fixed evaluation period. Production deployment, product/service integration,
and commercial redistribution require a separate written license; contact
`pinsight.licensing@gmail.com`. Intel Pin, STAPIN, BSD-licensed companion files,
workloads, and other third-party components retain their own terms. PinSight is
proprietary software, not an open-source implementation.

Cite the paper and versioned artifact using [CITATION.cff](CITATION.cff). Do not
replace the version DOI with the Zenodo draft record number.
