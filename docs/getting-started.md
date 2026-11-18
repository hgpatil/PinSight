# Getting started

## Private review today

This repository does not fetch the unpublished Zenodo draft. Obtain the private archive only through the separately authorized review channel, verify the supplied out-of-band SHA-256, extract it, and pass the absolute extracted `release` path as `ARTIFACT_DIR`.

```bash
make ARTIFACT_DIR=/absolute/path/to/release check
make ARTIFACT_DIR=/absolute/path/to/release docker.build
make ARTIFACT_DIR=/absolute/path/to/release test
make ARTIFACT_DIR=/absolute/path/to/release results
```

The artifact launcher records an immutable Docker image ID, uses network-disabled runtime containers, creates unique result leaves, preserves the first failure, and performs the formal POV-Ray finalizers. It never performs global Docker cleanup.

If interactive sudo is the approved Docker access method:

```bash
make SUDO=1 ARTIFACT_DIR=/absolute/path/to/release check
```

Passwordless sudo and docker-group membership are not requirements. Docker access is effectively root-equivalent.

## Future public workflow

Once an exact Zenodo version is published and approved, this repository may add a release manifest and `artifact.fetch` command. It must bind a public DOI/record URL to an archive name, byte count, SHA-256, and compatible repository commit. Until then, no automatic download command is supported.
