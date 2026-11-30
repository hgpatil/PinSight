# Scientific scope

The paper evaluates the full STAPIN-enabled research system. This edition distributes
four selected demonstrations as precompiled binary STAPIN tools and provides a
separate native-only PinSight Core for interactive investigations. Core does not
provide source parameter names, source types, local variables, object layouts,
source expressions, or source-line mappings.

Core qualification covered deterministic LULESH, xz, and BYOB investigations
and three bounded live Codex sessions. It does not establish general agent
correctness, strict blindness, model superiority, complete noninterference, or
Claude compatibility. Routine-entry frequency is not elapsed-time hotness;
pointer constancy is within one run; the BYOB signature and layout were supplied
by the developer. Application-output equality is useful evidence, not proof of
complete noninterference.

The common binary evaluation reproduces selected observations, not the entire
historical experiment campaign and not programmable STAPIN development.

The exact `1.0.0-core` archive was subsequently reproduced on a second
author-operated Linux x86-64 host. Archive/internal verification, both image
builds, all four workload validators, the unmodified Core installation check,
eight-tool discovery, and an interactive LULESH investigation completed. The
retained LULESH JSON aggregates were independently recomputed and agreed with
the agent report. This is not independent third-party reproduction and does
not independently prove full instrumentation correctness. Formal POV-Ray WT4
container finalization was not performed on that host. Logical session success
was followed by launcher SIGTERM/exit 143 with a cleanup receipt establishing
container absence; it was not a normal launcher exit.
