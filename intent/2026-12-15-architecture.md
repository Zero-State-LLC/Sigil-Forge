# Intent for architecture governance

## Problem

Several modules implement the same geometry or test setup independently.
Changes to one path can leave a second caller behind. The package has no
automated check for internal cycles or repository-wide static type check.

## Proposed outcome

Use a single owner for each shared rule, migrate the consumers and remove the
old code. Pin existing behavior first, compare small alternatives, and enforce
decisions with tests. Record evidence and open decisions in the checkout.

## Affected users / systems

Offline CLI and Python callers, Hermes and standalone operators, artifact
consumers and maintainers running either test tree.

## Constraints / non-goals

Keep the stdlib path, CLI and Python entry points, output bytes, historical
formats, state locations and error semantics. Keep public and private data
separate. No runtime skill edits, new hosts, policy changes, new authority
geometry, efficacy claims, reference writes, deployment or publication.

## Open questions

The owner retains product, migration and major design decisions. Record
those separately if encountered. No such choice is needed to remove
identical code with pinned interfaces.

## Verified / assumed claims

| Claim | Label | Basis |
|---|---|---|
| Kamea, plates and seals each search the same square | OBSERVED | Three identical searches at f135b17, three distinct missing-value policies |
| Both test trees reset the same state variables | OBSERVED | Both conftest files at f135b17 |
| One implementation can preserve all callers | INFERRED | Require baseline and migration checks per change |

## Author / date

Codex, 2026-12-15. Scope supplied by the operator's architecture governance
brief in this session. Only routine behavior-preserving refactoring is authorized.
