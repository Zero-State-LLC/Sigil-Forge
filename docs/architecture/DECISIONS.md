# Architecture decisions

## 001 · Shared channel reports and typed boundaries

Two candidates started at `f135b17`. Both passed the package type check. One nested the procedural constructor inside the resolver, the other let three branches fall through to a shared return. The nested version preserves early returns, attaches the specific fallback note at its decision point and avoids mutable fallback-path bookkeeping. A table of strategies would add dispatch without removing a decision.

The report shape alone was too small for a module. Ownership of the stable order and last-report-wins merge makes `channels` useful to both the SVG writer and the run assembler. Their previous constructors and ordering loops are gone. The existing SVG type is still importable. The packet owns its schema version. The proof registry uses its existing protocol. An optional AES class is selected once per operation. No backend, algorithm or wire value changed.

The two pytest roots previously created separate temporary state directories and cleared the same environment variables. A root conftest now performs that work before collection. Source-path setup and audit realpath normalization stay where they apply.

## 002 · Exact artifact bytes and installer targets

Windows text-mode descriptor reads shortened the PNG signature from eight bytes to five. Both read paths now request binary mode, with unchanged size, file type and link checks. A duplicate flag expression passed the same examples but left two places to fix the next flag. One bounded-file open helper owns the flags.

Native text output retains its existing encoding and line endings. The storyboard writes the precise bytes it hashed and restores the precise bytes it saved. An initial global newline change would have changed unrelated Windows files. Review rejected it. The legacy Windows reader recognizes uniformly CRLF-terminated sheets on Windows. Mixed spellings and additional material still fail canonical comparison.

A checkout located at `/repo` exposed the installer's extra separator at the root parent. Strip redundant join separators before applying the existing target checks. Keep source, system directory and outside-home refusals distinct. No activation or release was requested.
