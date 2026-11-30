# PinSight: AI-Assisted Dynamic Program Analysis

PinSight enables an external coding agent to investigate native applications
with Intel Pin: discover binary structure, author task-specific C++
instrumentation, compile and execute it on demand, and return inspectable
runtime evidence. **PinSight is not an LLM.** The agent reasons about the
investigation; PinSight provides the bounded instrumentation and evidence
pipeline.

**[Research paper](#research-paper)** *(arXiv identifier pending)* ·
**[Versioned research artifact](https://doi.org/10.5281/zenodo.24290975)** ·
**[Getting Started](docs/getting-started.md)** ·
**[See PinSight in Action](docs/examples/PinSight_Core_Example_Session_20261130.md)**

[![Codex requests approval to run agent-generated native Pin instrumentation through PinSight Core](docs/examples/images/synthesize-tool-approval.webp)](docs/examples/PinSight_Core_Example_Session_20261130.md)

*An actual author-operated PinSight Core session: Codex presents generated
native Pin instrumentation for developer approval before compilation and
execution. [Follow the illustrated walkthrough.](docs/examples/PinSight_Core_Example_Session_20261130.md)*

## Why PinSight

Native program analysis often requires a developer to translate a question
into low-level instrumentation, manage a toolchain, run the target safely, and
connect observations back to the question. PinSight makes that workflow
available through the Model Context Protocol (MCP). A coding agent can select
bounded analysis operations or generate a purpose-built Pintool, while the
developer retains the generated source, structured results, application
output, and execution receipts for independent review.

The research and software distinguish four delivery boundaries:

- **STAPIN** extends Intel Pin with source-level semantic access. The paper
  studies the resulting semantic instrumentation model. The public artifact
  supplies a binary-only STAPIN evaluation for four selected demonstrations;
  it does not distribute STAPIN headers or implementation source.
- **The full STAPIN-enabled PinSight research implementation** is the
  MCP-based, agent-directed system evaluated in the paper. It combines STAPIN
  semantic exploration with generated instrumentation.
- **PinSight Core** is an independently usable native-Pin edition. It requires
  no STAPIN components and intentionally provides binary-level, rather than
  source-level semantic, discovery.
- **The binary-only STAPIN scientific evaluation** uses six precompiled tools
  to reproduce four selected demonstrations without exposing a programmable
  STAPIN development environment.

The current public edition cannot perform interactive STAPIN-enabled
investigations. Future integration is intended if STAPIN becomes available and
applicable licensing permissions permit distribution; no availability date or
distribution right is promised.

PinSight Core supports:

- native image and routine discovery, including available mangled and
  demangled routine identities;
- agent-generated, task-specific C++ Pintools;
- on-demand compilation and execution using native Intel Pin APIs;
- routine and instruction counting, register observation, memory tracing, and
  investigation-specific aggregation;
- structured observations, generated-code custody, captured application
  output, and execution/cleanup evidence; and
- Bring Your Own Binary investigations for compatible Linux x86-64 targets.

## Demonstrations

PinSight Core has been exercised through three bounded live Codex workflows
using task-specific native instrumentation:

- **LULESH routine-entry profile.** Codex discovered the main-image routine
  population, generated a custom profiler, ranked the most frequently entered
  routines, and retained independently recomputable aggregates. This measures
  entry frequency, not elapsed-time hotness.
- **xz runtime invariant.** For the packaged compression workload, Codex
  instrumented `bt_find_func` at routine entry, aggregated its complete
  invocation population, and tested a developer-specified pointer invariant.
  This does not claim source-parameter discovery or compare absolute pointer
  values across runs.
- **Bring Your Own Binary.** Given the function signature and object layout,
  Codex generated safe native instrumentation for a user-built
  `transform(const Item *, int)` fixture, recovered runtime argument/member
  observations, and preserved exact application output. The signature and
  layout were developer-supplied; Core did not discover source types or object
  layout.

All three investigations preserved the relevant application output and were
scored against independent, frozen acceptance criteria. These demonstrations
are product qualification cases, not claims of general correctness, strict
agent blindness, complete noninterference, or model superiority.

## Versioned research artifact

The research artifact is version **`1.0.0-core`**, with version DOI
[`10.5281/zenodo.24290975`](https://doi.org/10.5281/zenodo.24290975).

- Archive: `stapin-pinsight-research-artifact-1.0.0-core.tar.gz`
- SHA-256: `edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54`
- Planned publication date: `2026-11-30`

The artifact contains two independent environments:

1. **Binary-only STAPIN scientific evaluation:** six precompiled Pintools and
   four validators reproduce selected paper demonstrations without a coding
   agent or STAPIN development headers.
2. **Interactive native-only PinSight Core:** native binary discovery and
   agent-directed instrumentation, with no STAPIN build-time, installation, or
   runtime dependency.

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

### Clone and preflight

Begin with the companion repository, then run its read-only prerequisite
checker before downloading the artifact:

```sh
git clone https://github.com/hgpatil/PinSight.git
cd PinSight
make preflight
```

The checker reports concise `PASS`, `FAIL`, and `WARN` results. It verifies the
mandatory deterministic-evaluation prerequisites, including Docker daemon
access from a detached subprocess with no controlling terminal or interactive
input. It never installs packages, invokes `sudo`, changes permissions or group
membership, starts containers, or builds images. A failure returns nonzero and
includes an actionable remedy.

Before an optional live Codex investigation, also run:

```sh
make preflight.live
```

That additional check verifies that the Codex CLI is installed, but does not
invoke a model, inspect credentials, or claim that authentication is valid.
The intended workflow is **Clone → Preflight → Download → Verify → Build →
Validate → Investigate**.

### Download and verify

The direct Zenodo file URL below is the intended form and is **pending
verification after publication**. The DOI landing page is authoritative until
the published download has been checked.

```sh
export ARCHIVE=stapin-pinsight-research-artifact-1.0.0-core.tar.gz
export EXPECTED_SHA256=edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54

# Pending verification after publication:
export ARTIFACT_URL="https://zenodo.org/records/24290975/files/$ARCHIVE?download=1"
curl -fL "$ARTIFACT_URL" -o "$ARCHIVE"
printf '%s  %s\n' "$EXPECTED_SHA256" "$ARCHIVE" | sha256sum --check --strict
tar -tzf "$ARCHIVE" >/dev/null
tar -xzf "$ARCHIVE"

export ARTIFACT_DIR="$PWD/stapin-pinsight-research-artifact-1.0.0-core"
make ARTIFACT_DIR="$ARTIFACT_DIR" check
```

The companion repository contains documentation and thin Make wrappers; the
downloaded artifact contains the executable payload and its own
`START_HERE.md`. Keep the archive checksum verification as a mandatory step.

## Prerequisites and Docker access

The distributed edition targets Linux x86-64 and requires Docker, Python 3.10
or later, GNU Make, `jq`, `curl`, `sha256sum`, and `tar`. Building the two
Docker environments requires network access to obtain declared build
dependencies; normal runtime is network-disabled. The preflight recommends 5
GiB of free storage rather than enforcing a hard threshold: this allows for the
174 MiB download, extraction, two approximately 0.6–0.8 GB images, Docker build
layers, and retained evidence, while actual use varies with the Docker storage
driver and investigation output.

This release supports ordinary noninteractive Docker access. Verify it through
the detached subprocess exercised by `make preflight`; foreground or
interactive access alone is insufficient. See
[Getting Started](docs/getting-started.md) and
[Troubleshooting](docs/troubleshooting.md).

Membership in the Docker group commonly grants root-equivalent host privileges
and therefore requires administrator approval. Rootless Docker has not been
qualified for this artifact and is not claimed as supported. Passwordless
`sudo` is not the default recommendation.

## Deterministic quick start

These checks do not require model credentials or a paid agent session:

```sh
export ARTIFACT_DIR=/absolute/path/to/extracted/stapin-pinsight-research-artifact-1.0.0-core
make ARTIFACT_DIR="$ARTIFACT_DIR" check
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check.concise
```

The evaluation and Core images are independent. `eval.run-all` runs the four
binary-only STAPIN demonstrations; `core.check` performs a deterministic Core
installation and synthesis check. Inspect retained evidence rather than using
process exit zero alone as proof of a scientific result.

These recommended companion targets retain complete output under
`.artifacts/logs/` while showing concise progress and elapsed status. The
runner preserves the underlying exit status. It reports scientific
`VALIDATORS_PASS` only after finding all four evaluation PASS markers, and
`CHECK_PASS` only after the Core completion marker; build success is reported
only as command success. The wrapper has offline unit/static qualification in
this repository and is not claimed as a separately executed end-to-end
qualification campaign. See
[Evaluation and concise output](docs/evaluation.md).

Use the ordinary targets when troubleshooting or when immediate full output is
preferred:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all
make ARTIFACT_DIR="$ARTIFACT_DIR" core.build
make ARTIFACT_DIR="$ARTIFACT_DIR" core.check
```

For optional live investigations, continue with:

- [Getting Started](docs/getting-started.md) — installation, Docker admission,
  and MCP registration;
- [PinSight Core Edition](docs/core-edition.md) — the native-only product model
  and supported MCP surface;
- [LULESH routine-entry profile](docs/tutorial-lulesh.md);
- [Packaged xz invariant](docs/tutorial-xz.md);
- [Bring Your Own Binary](docs/tutorial-byob.md);
- [Understanding Results](docs/understanding-results.md); and
- [Troubleshooting](docs/troubleshooting.md).

Live tutorials require a separately installed and authenticated Codex client,
working detached Docker access, and user approval appropriate to the requested
operations. Applications can execute multiple times during exploration and
synthesis; use particular care with targets that have side effects.

## Qualification status

The exact archive and internal checksums passed on a second author-operated
Linux x86-64 host. That host built both environments, passed all four workload
validators and the unmodified Core installation check, connected Codex to all
eight Core tools, and completed an interactive LULESH investigation with
retained source, results, output, and cleanup evidence. Aggregate metrics were
independently recomputed from the retained JSON and agreed with the agent's
report. This is author-operated second-host reproduction, not independent
third-party reproduction or an independent proof of complete instrumentation
correctness. Formal POV-Ray WT4 container finalization was not performed on
that host. The MCP launcher ended through handled SIGTERM with exit 143 after
logical session completion; its cleanup receipt and a final Docker listing
both established container absence.

## Research paper

The five-author manuscript is titled *STAPIN and PinSight: Extending Intel Pin
with Source-Level Semantics for AI-Assisted Program Analysis*. An arXiv
identifier is pending; this README will link to the versioned paper after it is
available. The manuscript describes the full STAPIN-enabled research system,
while this public edition separates the binary-only STAPIN evaluation from the
independent native-only PinSight Core environment.

Use [CITATION.cff](CITATION.cff) to cite the paper and versioned artifact.
See the [paper, repository, and artifact map](docs/paper-artifact-map.md) for
the final Section 8 WHAT/WHY-to-HOW alignment.

## Project background

PinSight is independent research and technology development by Harish Patil,
building on extensive systems-tool work with Intel Pin, PinPlay, PinPoints,
LoopPoint, and XPU-Point, as well as dynamic instrumentation, debugging, and
program analysis. The paper and its scientific results retain the stated
five-author attribution. This repository is the companion integration and
documentation hub for research collaboration, software evaluation, community
feedback, and licensing inquiries.

The project is designed to make generated instrumentation and runtime evidence
inspectable. It does not replace expert review of the target, the generated
Pintool, or the resulting scientific claims.

## Licensing

Original companion integration code, tests, and documentation in this
repository are BSD-3-Clause except where a file states different terms. This
repository contains no proprietary PinSight executable, PinSight implementation
source, Intel Pin kit, STAPIN SDK, or research-artifact binary payload.

The separately distributed **PinSight Core executable is proprietary; it is
not open-source software.** Designated proprietary Core components are licensed
under the PinSight Research and Evaluation License v1.0. That license permits
personal and academic research and internal commercial research/evaluation,
testing, benchmarking, and nonproduction proof-of-concept use without a fixed
duration. Production deployment and commercial redistribution require
separate authorization.

Intel Pin, the binary STAPIN evaluation components, workloads, and other
third-party materials retain their own licenses and notices. The PinSight
license does not replace or broaden those terms. See the artifact's component
inventory and `licenses/` directory before use or redistribution.

Commercial licensing inquiries: **pinsight.licensing@gmail.com**
