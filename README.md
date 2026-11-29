# PinSight

PinSight Core lets Codex investigate compatible native applications with Intel
Pin. **PinSight is not an LLM.** Codex chooses an investigation, uses bounded
native image/routine discovery, authors a task-specific Pintool, and asks Core
to compile and execute it. Core retains generated C++, structured observations,
application output, and cleanup evidence.

## Versioned research artifact

The research artifact is version `1.0.0-core`, with version DOI
[`10.5281/zenodo.24290975`](https://doi.org/10.5281/zenodo.24290975).
- archive: `stapin-pinsight-research-artifact-1.0.0-core.tar.gz`
- SHA-256: `edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54`
- planned publication date: `2026-11-30`

After publication, verify the archive checksum, extract it, and begin with
`START_HERE.md`. The artifact contains two independent environments:

1. an agent-free, precompiled binary STAPIN evaluation reproducing four
   selected paper demonstrations; and
2. native-only PinSight Core, which does not contain or require STAPIN headers,
   STAPIN/TCF source, or STAPIN runtime components.

```mermaid
flowchart LR
  subgraph Host
    U[Researcher]
    A[Codex]
    L[BSD companion launcher]
    O[Evidence directory]
  end
  subgraph Core[Network-disabled Core container]
    M[PinSight Core MCP]
    C[C++ compiler]
    P[Intel Pin and generated Pintool]
    T[Target executable]
  end
  U -->|question and approvals| A
  A <-->|MCP over stdio| L
  L <--> M
  M --> C --> P -->|instruments| T
  M -->|source, result, receipts| O
  T -->|captured stdout and stderr| O
  U -->|independent verification| O
```

## Quick start

```sh
export ARTIFACT_DIR=/absolute/path/to/extracted/stapin-pinsight-research-artifact-1.0.0-core
make ARTIFACT_DIR="$ARTIFACT_DIR" check
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check
```

These deterministic checks require no model credentials. The optional live Core
tutorials require a separately installed and authenticated Codex client and
detached Docker access. See [the Core guide](docs/core-edition.md),
[getting started](docs/getting-started.md), [xz](docs/tutorial-xz.md), and
[BYOB](docs/tutorial-byob.md).

## Licensing

Original companion integration code, tests, and documentation are BSD-3-Clause
except where a file states different terms. This repository contains no
proprietary PinSight executable, implementation source, Intel Pin kit, STAPIN
SDK, or research artifact binary payload.

The separately distributed PinSight Core executable is proprietary and is
licensed under the PinSight Research and Evaluation License v1.0. It permits
personal and academic research and
internal commercial research/evaluation, testing, benchmarking, and
nonproduction proofs of concept without a fixed duration. Production deployment
and commercial redistribution require separate authorization; contact
`pinsight.licensing@gmail.com`. Other components retain their own terms.

Use [CITATION.cff](CITATION.cff) to cite the paper and versioned artifact.
