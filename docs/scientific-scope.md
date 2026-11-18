# Scientific scope

The reviewed binary artifact contains five bounded demonstrations:

- `pinsight.synthesis`: deterministic MCP initialization, discovery, supplied-source synthesis, compilation, execution, and eight known semantic values;
- `workload.lulesh`;
- `workload.xz`;
- `workload.povray.wt1`;
- `workload.povray.wt4.cplus`.

The four workload selections directly exercise STAPIN. The PinSight selection uses the real binary MCP server and supplied public Pintool source. It is not autonomous LLM investigation, does not require model credentials, and does not establish general agent effectiveness or template-backed synthesis.

The Docker build uses networked Ubuntu package resolution and is not hermetic. Runtime demonstrations use `--network none`. The artifact does not reproduce proprietary SPEC experiments, historical performance tables, GPU/XPU results, or Pin 4.0 measurements.

PinSight remains binary-only. This repository does not contain PinSight, STAPIN, or TCF implementation source.
