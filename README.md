# PinSight

PinSight lets a coding agent investigate a running native program with Intel Pin and STAPIN. **PinSight is not an LLM.** The agent decides what to ask and what instrumentation to generate; PinSight provides MCP tools for semantic exploration, Pintool compilation, execution, and evidence retention.

## Research artifact — private co-author preview

The current PinSight front end is compatible with the STAPIN/PinSight RC10 research artifact.

**Version:** `1.0.0-binary-rc10-coauthor-review-1`

The research artifact is available through the private Zenodo access link circulated separately to the co-authors.

Download and extract the artifact, then follow the instructions in `release/START_HERE.md`.

**Archive filename:**

`stapin-pinsight-research-artifact-1.0.0-binary-rc10-coauthor-review-1-PRIVATE_REVIEW_ONLY.tar.gz`

**SHA-256:**

`5fa952924c68fc1563a92f568c6f633354f4d857c4112cc12c16251c001fd7fb`

The artifact is currently restricted to authorized private review and testing.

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

## Security and status

Docker access is effectively root-equivalent. Interactive authentication does not necessarily authorize the detached `sudo -n docker ...` calls used by an MCP server. Ask the system administrator for an appropriate local policy; this project does not recommend universal passwordless sudo, Docker-group membership, sandbox bypass, or daemon reconfiguration.

The repository and artifact remain private. Existing component licenses apply; no new evaluation license or public redistribution authorization is implied.
