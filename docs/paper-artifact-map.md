# Paper, repository, and artifact map

The 14-page paper explains **what** each stage does and **why** it matters. This
repository explains **how** to perform each stage. The versioned Zenodo artifact
contains the exact software, inputs, validators, notices, and standalone
`START_HERE.md` needed for reproduction.

| Paper subsection | WHAT and WHY in the paper | HOW in this repository | Exact reproducibility material |
|---|---|---|---|
| 8.1 Overview and Availability | Defines STAPIN, the full research implementation, binary evaluation, and Core boundaries | README architecture, availability, and edition scope | Artifact README, component inventory, release metadata |
| 8.2 Execution Environment and Artifact Integrity | Defines supported environment and integrity expectations | [Getting Started](getting-started.md), `make preflight`, download/checksum procedure | `START_HERE.md`, `SHA256SUMS`, Docker recipes |
| 8.3 Deterministic STAPIN Demonstrations | Explains the four questions, selected observations, and why agent-free reproduction is useful | [Evaluation guide](evaluation.md), concise or verbose Make targets | Six precompiled tools, four validators, workload sources/inputs |
| 8.4 Independent Core Environment and Installation Check | Explains the native-only boundary and deterministic end-to-end check | [Core edition](core-edition.md), `core.build.concise`, `core.check.concise` | Core executable, Docker recipe, fixture, installation check |
| 8.5 Connecting a Coding Agent to PinSight Core | Explains MCP, discovery, synthesis, approval, and evidence flow | [LULESH setup](tutorial-lulesh.md), registration and approval modes | Launcher, connection schema, eight-operation MCP server |
| 8.6 Tutorials: Packaged Applications | Explains the LULESH and xz questions and their scientific limits | [LULESH](tutorial-lulesh.md), [xz](tutorial-xz.md), [example session](examples/PinSight_Core_Example_Session_20261130.md) | Packaged targets/inputs and retained result interfaces |
| 8.7 Tutorial: Bring Your Own Binary | Explains developer-supplied facts and runtime recovery | [BYOB tutorial](tutorial-byob.md) | Example source, build instructions, target/output custody |
| 8.8 Interpreting Results and Retaining Evidence | Explains source/result/completion/output/status/cleanup distinctions | [Understanding Results](understanding-results.md), [Troubleshooting](troubleshooting.md) | Generated source, structured result and receipt layouts |
| 8.9 Scope and Licensing | States scientific limits, reproduction status, mixed licensing, and proprietary boundaries | [Scientific Scope](scientific-scope.md), README licensing | Component-specific licenses, notices, coverage inventory |

The current edition cannot perform interactive STAPIN-enabled investigations.
It provides a binary-only STAPIN evaluation and an independent native-only Core
environment. Future semantic integration remains conditional on STAPIN
availability and applicable licensing permissions.
