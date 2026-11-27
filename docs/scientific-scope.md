# Scientific scope

The artifact contains five bounded demonstrations: deterministic PinSight synthesis plus LULESH, xz, POV-Ray WT1 and POV-Ray WT4 STAPIN demonstrations. It excludes proprietary SPEC materials and is not a performance benchmark.

RC10 also passed one bounded direct Codex and one bounded direct Claude Code xz investigation. Both independently obtained 155,234 `bt_find_func` entries and constant `son`, matching the frozen oracle. Codex used STAPIN discovery plus agent-authored native Pin instrumentation. Claude used STAPIN discovery, bounded STAPIN expression evaluation, a fixed call-count cross-check and full-population native Pin instrumentation.

Every successful recovery execution preserved exact packaged-native stdout (34,496 bytes, SHA-256 `04dcbbcca26e90b9200605c874f3eda0e2796a4de351bab678c3c0cc1e0272e7`) and empty stderr. Application exit attribution can remain unknown even when Pin returns zero and producer completion is valid.

These are functional demonstrations, not blinded/statistical comparisons or proof of general agent effectiveness. Claude permission compliance was partial because its session transitioned from Manual to Auto. Networked image construction is non-hermetic; runtime containers have no network. BYOB targets compatible x86-64 Linux ELF/DWARF and does not make malicious code safe.

The public companion's original integration code, tests, and documentation are
BSD-3-Clause licensed except where a file carries a separate notice. It contains
no PinSight implementation source or binary. The separately distributed binary
artifact and its components have mixed terms; technical qualification is not a
claim that every component is open source or suitable for production. The
proposed proprietary PinSight license remains conditional on legal review and
explicit adoption.
