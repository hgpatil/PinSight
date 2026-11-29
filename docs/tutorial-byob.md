# Bring Your Own Binary

Follow the artifact's `docs/TUTORIAL_BYOB.md`; it contains the complete source,
build command, answer-free prompt, registration procedure, and evidence checks.
The developer supplies the `transform(const Item *, int)` signature, System V
x86-64 ABI, and integer layout at offset zero. Core does not discover those
source facts.

Codex uses native routine discovery, authors a task-specific Pintool, observes
routine-entry arguments, and uses `PIN_SafeCopy` for memory reads. The qualified
run found four entries, values 3, 5, 8, and 13, constant factor 7, and exact
native output. Treat those as post-investigation verification values, not prompt
content. Repeated exploration/synthesis may execute a target multiple times;
use caution with side effects.
