# PinSight

PinSight is an agent-facing MCP system for bounded dynamic instrumentation and source-level semantic observation built on Intel Pin and STAPIN. This repository is the planned project home; it remains private and is not yet a public software release.

The PinSight implementation is distributed as a binary-only component of the separately reviewed reproducibility artifact. STAPIN is the semantic instrumentation foundation and is maintained under its own authorship and release path. This repository does not publish PinSight, STAPIN, or TCF implementation source.

## Artifact status

The current artifact is under private co-author review. No public Zenodo DOI or archive URL has been approved, so this repository intentionally contains no private-preview link or token.

Authorized reviewers who already possess an extracted artifact can use this repository's front end by naming its `release` directory:

```bash
make help
make ARTIFACT_DIR=/absolute/path/to/release check
make ARTIFACT_DIR=/absolute/path/to/release docker.build
make ARTIFACT_DIR=/absolute/path/to/release test
make ARTIFACT_DIR=/absolute/path/to/release results
```

Use `SUDO=1` on the same invocation if the host requires interactive `sudo docker`. `make pinsight` runs only the deterministic MCP synthesis selection and is an alternative to the complete five-selection `make test`, not a retry mechanism.

See `docs/getting-started.md` and `docs/scientific-scope.md`. The pre-existing material under `Documents/` is preserved as historical/project-positioning material and has not been rewritten by this integration preparation.

## Future public artifact

After publication approval, a versioned release manifest may identify an exact public Zenodo record, archive byte count, and SHA-256. A future fetch command must verify those values before extraction and must never use an unpublished preview URL, a moving “latest” link, or a hash obtained from the downloaded payload itself.

## Licensing

The existing repository `LICENSE.md` is preserved. The new root `Makefile` and `scripts/artifact.py` carry explicit BSD-3-Clause file notices; their complete license text is `scripts/LICENSE`. Third-party and artifact-component licenses remain with the corresponding Zenodo payload and are not superseded here.
