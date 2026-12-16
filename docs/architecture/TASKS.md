# Optimization task pool

| Priority | Scope | Evidence and disposition |
|---|---|---|
| Closed | Channel ownership, provider fallback, test state and type checking | ADR 001. The first scan found two constructors, two ordering implementations, four identical rendering calls, two state resets and 30 type diagnostics. |
| Closed | Exact carrier reads, storyboard write and rollback, installer target join | ADR 002. New regression tests exercise both byte readers and the root parent path. |
| Closed | Envelope dependency cycle | ADR 003. Engine imports are acyclic. Both payload length probes now use the wire owner. |
| Closed | Data identity | ADR 003. One file streaming loop, one spec digest, one artifact version lookup and byte-derived domain labels. |
| High | Geometry | Three cell searches and two raster walkers repeat rules. Keep missing-cell policies, clipping, opacity and tick order local. |
| High | Operator choices and diagnostics | Compare wizard and argparse lists to the actual profiles. Check and doctor repeat frontmatter reporting. Different commands intentionally expose different subsets. |
| Review | Inert test clause | `tests/test_paths.py` includes an always-true disjunction before a live assertion. Track it locally for the owner. No issue or other external message was authorized. |

## Owner decisions outside this refactor

- A new public digest scheme would change compatibility and privacy expectations. The public manifest intent explicitly reserves this choice.
- Including data in the wheel, signing boards, changing release policy or turning optional proof tools into requirements needs owner approval. Keep documented behavior.
- The local Linux run verified the pinned Noir tools. Keep the required CI job intact.
