# Copyright (C) 2026 Harish Patil
# SPDX-License-Identifier: BSD-3-Clause

PYTHON ?= python3
ARTIFACT_DIR ?=
LAUNCHER := scripts/artifact.py

.PHONY: help check docker.build test pinsight results

help:
	@$(PYTHON) $(LAUNCHER) help

check docker.build test pinsight results:
	@$(PYTHON) $(LAUNCHER) $@ --artifact-dir "$(ARTIFACT_DIR)"
