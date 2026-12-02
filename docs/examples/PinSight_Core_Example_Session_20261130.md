# PinSight Core in Action
## Reconstructed author-operated example session — November 30, 2026

**Evaluator:** Harish Patil (author-operated reproduction)

**Edition:** 1.0.0-core

**Repository:** https://github.com/hgpatil/PinSight

**Research artifact:** https://doi.org/10.5281/zenodo.24290975 (reserved DOI at time of test)

**Research paper:** the identifier was pending at the time of test; the paper
is now available as [arXiv:2612.00363v1](https://arxiv.org/abs/2612.00363v1).

This screened public example was reconstructed from retained terminal outputs and interactive observations from the November 30 evaluation. It is not a verbatim transcript, independent third-party reproduction, or a claim of publication. Private machine paths, credentials, and unrelated research state are omitted. The archive was tested before public release.

The screenshots are actual captures from that author-operated session. The
surrounding prose reconstructs the sequence from retained evidence; it does
not purport to reproduce every terminal line or approval event verbatim.

## 1. What is being evaluated?

The distribution separates two environments: an agent-free, binary-only STAPIN scientific evaluation and an interactive native-Pin PinSight Core environment. Core does not provide STAPIN source-level semantics. The integrated STAPIN-enabled PinSight research implementation is not distributed in this edition.

The objective was to experience the software as a user, identify documentation friction, and establish second-host evidence without changing the sealed archive.

## 2. Installation and integrity

Host: Linux x86-64, Docker 29.1.3, Python 3.14.4, GNU Make 4.4.1, jq 1.8.1. Codex CLI 0.172.0.

Archive: `stapin-pinsight-research-artifact-1.0.0-core.tar.gz` (182,130,493 bytes).

```text
SHA-256 edbbe6f56cf544607ef104d7af0b11d1a947e1b513e725c209460158dff38f54
```

The archive was transferred from the Mac, verified, freshly extracted, and its internal manifest checked using `sha256sum -c SHA256SUMS`. All reported entries passed.

Initially ordinary Docker access failed. Interactive sudo worked, but a detached `sudo -n docker ps -q` returned `sudo: interactive authentication is required`. The evaluator explicitly authorized Docker group membership on his own machine, reconnected, and verified ordinary and detached Docker access. Docker group membership grants root-equivalent privileges; this is not an automatic or universally appropriate remedy.

## 3. Agent-free scientific evaluation

The evaluation image was built using the distributed Dockerfile. The four workloads were executed with networking disabled, four CPUs, 8 GiB memory and a 512 PID limit.

| Stage | Observed result |
|---|---|
| STAPIN image build | PASS; 95.724 s |
| Four-workload execution | 14.394 s |
| LULESH | Validator PASS; semantic queries, source mapping and scientific output checks |
| xz | Validator PASS; semantic observations, native callsite reference and exact decompression |
| POV-Ray WT1 | Validator PASS; historical raster match |
| POV-Ray WT4 | Observer/process validator PASS; formal container finalization not performed |

These are four workload-validator passes, not four fully finalized container qualifications. Build and execution times are descriptive observations, not controlled performance benchmarks.

## 4. Core installation

The independent Core image built in 28.049 seconds. The image identity and inspection receipt were retained. After resolving detached Docker access, the unmodified installation check ran as an ordinary user:

```sh
time scripts/core-install-check.sh
```

```text
PASS
CORE_INSTALL_CHECK_PASS
real 0m5.822s
```

The check exercises actual MCP initialization, discovery, compilation, instrumentation execution, result/output checking and cleanup without invoking a model.

## 5. Preparing the interactive investigation

The LULESH executable was extracted from `/opt/workloads/bin/lulesh2.0` in the evaluation image. Its SHA-256 matched the previously qualified binary:

```text
0f9b6cb1e95d305efe6e66ff420f8d4d4890e6c1b741ec5107994ca4a965a2b1
```

Fresh target, output, agent and evidence directories were prepared. The target directory was mode 0755, executable 0555, output 0775, and private agent/evidence directories 0700. The launcher prepared a connection descriptor using the admitted Core image. An isolated Codex configuration was used to avoid changing the evaluator's primary Codex configuration; its temporary authentication copy was removed afterward.

The MCP server was registered using `codex mcp add pinsight` with the Python launcher, `serve --config`, and `ARTIFACT_RUNTIME_DIR`. The interactive client was launched with a read-only sandbox and on-request approval. An existing shell alias caused a duplicate `--no-alt-screen` option; invoking `command codex` resolved it.

The `/mcp` display confirmed `pinsight: connected (8 tools)`. The investigation prompt restricted use to PinSight.

## 6. Asking the investigation question

> Use only the PinSight MCP tools for this investigation. Among routine-entry events for routines enumerated in the main executable during `lulesh2.0 -s 3 -i 2`, which ten identities have the largest counts? Report counts, total population, and top-ten fraction. Coalesce aliases by runtime address; sort count descending then image-relative offset ascending. Preserve the generated instrumentation and runtime evidence. Explain what the observations establish and any relevant limitations. End the PinSight session when finished.

The agent received the question, not the expected numerical answer. This was an author-operated tutorial, not a blinded model experiment.

## 7. Human interaction and approvals

The evaluator initially selected individual approval for expected MCP operations. Repeated prompts interrupted the workflow, so session-scoped approval was selected for subsequent expected tool classes. New tool classes still required approval. No permanent global approval was requested.

![Codex approval dialog for PinSight Core start_session, showing the admitted LULESH invocation](images/start-session-approval.webp)

*Actual screenshot: Codex asks the developer to approve `start_session` with
the LULESH arguments. Approval is visible and deliberate; the screenshot is
not a reconstruction.*

After session admission, Core enumerated the main executable's available
routine identities. Codex then authored a task-specific C++ Pintool rather
than relying only on a fixed counter. Before PinSight compiled or ran that
source, the client presented the `synthesize_tool` request for approval.

![Codex approval dialog for synthesize_tool, with the beginning of agent-generated native Pin C++ visible](images/synthesize-tool-approval.webp)

*Actual screenshot: the client displays the generated native Pin source as
part of the `synthesize_tool` approval. Tool-level approval governs the tool
class and is not an argument-by-argument scientific review.*

For public documentation, offer individual approval for unfamiliar workloads and an explicitly opt-in streamlined mode for trusted tutorial workloads. Tool-level preapproval is not per-argument review or a guarantee of adversarial containment.

## 8. Results of the investigation

The interactive investigation completed in approximately 3 minutes 54 seconds (client display). The following aggregates were independently recomputed from the retained result JSON using jq, and agreed with the agent's reported values:

| Metric | Result |
|---|---:|
| Distinct routine addresses | 70 |
| Identities with observed entries | 57 |
| Total routine entries | 15,705 |
| Top-ten entries | 14,144 |
| Top-ten fraction | 90.06049028971665% |

### Top ten routine identities

| Image-relative offset (decimal) | Count | Routine identity (abbreviated for readability) |
|---:|---:|---|
| 53312 | 3360 | CalcPressureForElems .omp_fn.0 |
| 53456 | 3360 | CalcPressureForElems .omp_fn.1 |
| 50192 | 1120 | EvalEOSForElems .omp_fn.0 |
| 51184 | 1120 | CalcEnergyForElems .omp_fn.0 |
| 51376 | 1120 | CalcEnergyForElems .omp_fn.1 |
| 51936 | 1120 | CalcEnergyForElems .omp_fn.2 |
| 52096 | 1120 | CalcEnergyForElems .omp_fn.3 |
| 52848 | 1120 | CalcEnergyForElems .omp_fn.4 |
| 51008 | 352 | EvalEOSForElems .omp_fn.1 |
| 53664 | 352 | CalcSoundSpeedForElems .omp_fn.0 |

The application output reported 16 OpenMP threads, problem size 3, one MPI task, two iterations, final origin energy 1.027369e+04 and maximum relative symmetry difference 5.457625e-15. The energy and symmetry fields agreed with earlier qualified observations. Routine-entry frequency is not elapsed-time hotness. Earlier qualification reported 13,773 entries; thread configuration is a plausible explanation for the difference, not a verified causal attribution.

![Final Codex result showing the ranked LULESH routine-entry table, population accounting, evidence paths, and successful PinSight session completion](images/lulesh-investigation-results.webp)

*Actual screenshot: Codex reports the ranked routine-entry observations,
explains the measured population and its limitations, identifies retained
generated source and runtime evidence, and records successful PinSight
session completion. The numerical table is evidence from this particular
run, not a universal LULESH profile.*

## 9. Evidence and cleanup

Retained evidence included three generated synthesis C++ files, discovery instrumentation, two structured result JSON files, two completion markers, captured application stdout and a cleanup receipt. The selected result reported exit_code=0; this is not an independently established application exit status.

The generated C++ and structured result paths shown in the result screenshot
are container-visible evidence paths. The user-facing tutorial explains how
to locate the corresponding files below the mounted output directory and
recompute the reported aggregates without printing the full result JSON.

The launcher cleanup receipt reported `container_absent=true`, `interrupted=true`, `signal=15`, and `exit_code=143`. Final `docker ps -a` showed no containers. Thus removal was confirmed, but normal launcher termination was not. The temporary isolated authentication file was removed.

Aggregate reconciliation verifies the communicated arithmetic and ranking derived from the recorded observations; it does not independently establish complete instrumentation correctness.

## 10. Lessons for the public user experience

- Run a non-destructive prerequisite checker before downloading the archive, including detached Docker access.
- Provide explicit download, checksum, extraction and build commands.
- Retain full logs while displaying concise progress and PASS/FAIL summaries.
- Provide a self-contained LULESH tutorial with target extraction, MCP registration, client launch, approvals, verification and cleanup.
- Keep expected answers separate from the investigative prompt.
- Explain thread-dependent counts and distinguish scientific validation from resource cleanup.
- Make the arXiv appendix parallel to START_HERE: explain WHAT happens and WHY, while GitHub explains HOW.

## 11. Disposition

**ACCEPT WITH QUALIFICATIONS.** Both environments built on a second host, all four workload validators passed, the Core deterministic check passed, and a personal live Codex investigation produced inspectable runtime evidence with matching aggregate calculations. Formal POV-Ray WT4 container finalization and independent verification of every instrumentation count remain outside this session's established scope.

The exact Zenodo archive was preserved. Public release and redistribution authorization remained pending at the time of this example session.
