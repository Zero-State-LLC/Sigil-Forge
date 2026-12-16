# Sigil-Forge governance progress

## Goal

Every core business concept has one authoritative implementation behind a clear module interface, enforced by automated checks, with all existing behavior, data compatibility and external contracts preserved.

Systematically reduce architectural entropy across the entire codebase, standardize and normalize it, decouple its modules, and manage its complexity, gradually evolving it into a highly structured engineering system that is extremely easy to understand and maintain and well suited to large-scale parallel development by Agents.

## Done

1. Unified channel reporting, typed optional providers, test-state isolation and exact byte handling. Root-parent installer validation now works for a checkout at `/repo`. All 764 collected tests passed across native Windows and local Linux including the pinned proof tools. See the [verification record](docs/architecture/VERIFICATION.md).
2. Removed the carrier cycle, kept the original vault imports and unified file hashing, domain tags, version lookup and spec digests. All 779 tests have a passing result including real proofs. Use `python tests/test_architecture.py` for the current dependency graph.
3. Consolidated square projections and integer line traversal. Full geometry now takes one initial render. All 795 unique tests have passing coverage including the proof toolchain.
4. Shared ordered choices across the CLI, wizard and validators. Unified diagnostic aliases and strengthened the entry-script assertion. All 804 collected tests have passing results across Windows and local Linux, including all ten real proof cases. The 68-module import graph is acyclic. Type, lint, build, installation preview, offline evals and generated artifact verification passed.

## Next

No further behavior-preserving work is scheduled in this pass. See the [map](docs/architecture/README.md), [decisions](docs/architecture/DECISIONS.md), [verification commands](docs/architecture/COMMANDS.md) and [task pool](docs/architecture/TASKS.md). The local branch is `governance/canonical-owners`, based on `f135b17`. Temporary candidate worktrees were removed. No push, release or external issue.

## Open questions

The owner retains decisions about distribution of skill data, public digest migrations, signing, release policy and optional proof requirements. Native Windows portability is incomplete. The release round trip and rebuilt-board fixture stopped after repeated Windows failures, and passed on Linux. No hosted CI run was requested.
