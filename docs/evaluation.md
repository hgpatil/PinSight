# Binary-only STAPIN evaluation

The artifact's binary-only evaluation reproduces four selected scientific
demonstrations without a coding agent or a programmable STAPIN SDK. It is
separate from PinSight Core.

## Build and run

From the companion checkout, after setting `ARTIFACT_DIR` to the extracted
artifact root:

```sh
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.build.concise
make ARTIFACT_DIR="$ARTIFACT_DIR" eval.run-all.concise
```

The companion runner prints start, elapsed time, and PASS/FAIL summaries while
retaining complete stdout/stderr under `.artifacts/logs/`. It returns the
underlying command status. `eval.run-all.concise` additionally requires all
four `EVALUATION_PASS` markers before reporting `VALIDATORS_PASS`.

The four selections are:

1. `workload.lulesh`
2. `workload.xz`
3. `workload.povray.wt1`
4. `workload.povray.wt4.cplus`

The package runner writes structured evidence beneath
`$ARTIFACT_DIR/runtime/evaluation/results/`. Each result path must be fresh;
the runner refuses to overwrite earlier evidence. Inspect the statuses with:

```sh
find "$ARTIFACT_DIR/runtime/evaluation/results" \
  \( -name result.json -o -name summary.json \) -type f -print0 |
  sort -z | xargs -0 -r jq -r '[input_filename,.status] | @tsv'
```

An underlying process exit of zero is insufficient by itself. The four
package validators must each report `PASS`, and the retained observations and
application outputs remain available for inspection.

## POV-Ray qualification boundary

The normal `eval.run-all` path uses bind-mounted host result directories. Its
POV-Ray `summary.json` files validate the scientific observations, complete
population accounting, and decoded raster. A validator `PASS` through this
path is not the separate formal container-custody finalization.

Formal finalization requires a no-mount container run, preservation of the
stopped container's exact identity and inspection record, copying
`/tmp/result`, recording execution/copy/removal status in a receipt, removing
that exact container, and then invoking:

```sh
python3 "$ARTIFACT_DIR/common-stapin-evaluation/validators/finalize_povray_container.py" \
  --validator /path/to/copied/povray/validator.py \
  --iidfile "$ARTIFACT_DIR/runtime/evaluation/state/image.iid" \
  --image-inspect "$ARTIFACT_DIR/runtime/evaluation/state/image-inspect.json" \
  --container-inspect /path/to/container-inspect.json \
  --receipt /path/to/finalization-receipt.json \
  --result /path/to/result/summary.json \
  --output /path/to/finalized-assessment.json
```

The finalizer deliberately rejects incomplete custody inputs. The sealed
artifact supplies the finalizer but no single Make target automates creation
of its identity-bound receipt; do not improvise or label a mounted run as
formally finalized. On the second author-operated host all four workload
validators passed, but formal WT4 container finalization was not performed.

See the artifact's
`common-stapin-evaluation/documentation/USER_GUIDE.md` for expected scientific
observations and component-specific limitations.
