# Optimization task pool

| Priority | Scope | Evidence and disposition |
|---|---|---|
| Closed | Channel ownership, provider fallback, test state and type checking | ADR 001. The first scan found two constructors, two ordering implementations, four identical rendering calls, two state resets and 30 type diagnostics. |
| Closed | Exact carrier reads, storyboard write and rollback, installer target join | ADR 002. New regression tests exercise both byte readers and the root parent path. |
| Closed | Envelope dependency cycle | ADR 003. Engine imports are acyclic. Both payload length probes now use the wire owner. |
| Closed | Data identity | ADR 003. One file streaming loop, one spec digest, one artifact version lookup and byte-derived domain labels. |
| Closed | Geometry | ADR 004. Shared lookup, traversal and one initial render. Missing-cell policies, clipping and glow stay local. |
| Closed | Operator choices and diagnostics | ADR 005. Help, wizard, validation order, descriptions and both diagnostic aliases are covered. |
| Closed | Inert path assertion | The always-true disjunction is gone. Hiding the actual script now fails the check, even when the source package is present. |
| Blocked on native Windows | Release round trip and rebuilt storyboard fixture | The version rewrite of an LF checkout changes bytes on Windows. The original rebuilt-sheet fixture also assumes POSIX text handling. Both Windows checks stopped after the second failure. Both Linux checks passed. Preserve the existing assertions. No release writer was changed. |

The two portability defects are recorded locally for the owner. No external issue was authorized. A complete native Windows test matrix would also need POSIX-specific process and permission expectations addressed.

## Owner decisions outside this refactor

- A new public digest scheme would change compatibility and privacy expectations. The public manifest intent explicitly reserves this choice.
- Including data in the wheel, signing boards, changing release policy or turning optional proof tools into requirements needs owner approval. Keep documented behavior.
- The local Linux run verified the pinned Noir tools. Keep the required CI job intact.
