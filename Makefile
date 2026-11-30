# Copyright (C) 2026 Harish Patil
# SPDX-License-Identifier: BSD-3-Clause

PYTHON ?= python3
ARTIFACT_DIR ?=
LAUNCHER := scripts/artifact.py

.PHONY: help preflight preflight.live check docker.build test pinsight results mcp.prepare mcp eval.build eval.run-all core.build core.check core.prepare core.mcp eval.build.concise eval.run-all.concise core.build.concise core.check.concise

help:
	@printf '%s\n' \
	  'make preflight       Check mandatory host and detached Docker prerequisites.' \
	  'make preflight.live  Also check the optional Codex CLI (without invoking a model).' \
	  'make ARTIFACT_DIR=/path eval.build.concise   Retain full output and print a summary.' \
	  'make ARTIFACT_DIR=/path eval.run-all.concise Retain full output and require 4 PASS markers.' \
	  'make ARTIFACT_DIR=/path core.build.concise   Retain full output and print a summary.' \
	  'make ARTIFACT_DIR=/path core.check.concise   Retain full output and require CHECK_PASS.'
	@$(PYTHON) $(LAUNCHER) help

preflight:
	@$(PYTHON) scripts/preflight.py

preflight.live:
	@$(PYTHON) scripts/preflight.py --live-agent

eval.build.concise eval.run-all.concise core.build.concise core.check.concise:
	@$(PYTHON) scripts/run_logged.py --artifact-dir "$(ARTIFACT_DIR)" --target "$(@:.concise=)"

check docker.build test pinsight results mcp.prepare mcp eval.build eval.run-all core.build core.check core.prepare core.mcp:
	@$(PYTHON) $(LAUNCHER) $@ --artifact-dir "$(ARTIFACT_DIR)"
