# Architecture decisions

## 001 · Shared channel reports and typed boundaries

Two candidates started at `f135b17`. Both passed the package type check. One nested the procedural constructor inside the resolver, the other let three branches fall through to a shared return. The nested version preserves early returns, attaches the specific fallback note at its decision point and avoids mutable fallback-path bookkeeping. A table of strategies would add dispatch without removing a decision.

The report shape alone was too small for a module. Ownership of the stable order and last-report-wins merge makes `channels` useful to both the SVG writer and the run assembler. Their previous constructors and ordering loops are gone. The existing SVG type is still importable. The packet owns its schema version. The proof registry uses its existing protocol. An optional AES class is selected once per operation. No backend, algorithm or wire value changed.

The two pytest roots previously created separate temporary state directories and cleared the same environment variables. A root conftest now performs that work before collection. Source-path setup and audit realpath normalization stay where they apply.

## 002 · Exact artifact bytes and installer targets

Windows text-mode descriptor reads shortened the PNG signature from eight bytes to five. Both read paths now request binary mode, with unchanged size, file type and link checks. A duplicate flag expression passed the same examples but left two places to fix the next flag. One bounded-file open helper owns the flags.

Native text output retains its existing encoding and line endings. The storyboard writes the precise bytes it hashed and restores the precise bytes it saved. An initial global newline change would have changed unrelated Windows files. Review rejected it. The legacy Windows reader recognizes uniformly CRLF-terminated sheets on Windows. Mixed spellings and additional material still fail canonical comparison.

The release editor reads raw UTF-8 so a version change preserves each line ending, including mixed endings and the absence of a final newline. Its frontmatter pattern matches CR and LF boundaries without consuming them. The rebuilt test sheet uses the same UTF-8 bytes as the board writer. Keep the historical Windows reader and the strict expected-root check unchanged.

A checkout located at `/repo` exposed the installer's extra separator at the root parent. Strip redundant join separators before applying the existing target checks. Keep source, system directory and outside-home refusals distinct. No activation or release was requested.

## 003 · Wire formats below the product layer

Both options extracted the SF12 codec from the vault. A dedicated SF12 module duplicated SF11 prefix, validation and CRC work and needed another CLI registration. Keeping the shared logic in `stego_envelope` produced the smaller passing design. The PNG module owns RGB bit access. Statistics read just the prefix. Public inspection validates the envelope and returns four safe fields. The vault owns private documents, passphrases, bounded reads and embedding. Historical vault imports are aliases to the same functions. Raw SF1 reads still understand optional sealed tails. A public SF1 read ignores them. Raw and public invalid-magic diagnostics remain different.

Use `paths.file_digest` for existing local files and keep the proof-manifest keyword API. The historical wallpaper seed API distinguishes a byte buffer from a path. It retains that dispatch. Byte-domain constants own their public labels. The artifact version lookup uses the installed tree and preserves the partial-tree fallback. Doctor separately reports a missing version. The wallpaper spec owns canonical bytes before embedding and at receipt time. The privacy status changes between those calls. Caching one digest would break the receipt. Manifest hashing differs in Unicode policy and remains separate.

## 004 · Coordinate and raster ownership

A first-match scan per point and an index per path both preserved the matrix of coordinates and errors. The local index won on longer paths. It is rebuilt when needed and never cached globally. Each caller copies a center into a fresh point. The name path records missing values, plate paths skip them and reconstruction raises. Square order remains a kamea responsibility.

An opaque/alpha drawing function was faster for some layouts. Its opaque branch changed handling of fractional color inputs on the wallpaper path. The inclusive iterator keeps integer traversal in `layout_raster` and keeps compositing, opacity, clipping and glow local. Layout fill repeats one RGB triplet. No new drawing layer was needed.

The original constructor rendered primary geometry to PNG, decoded it, embedded a digest and overwrote that file with a second render when auxiliary geometry existed. The chosen path embeds directly into all available RGB layers once. It retries primary geometry and the optional SVG backend on failure. The later SF11 rebind is still required because the root only exists after the manifests are built. The unused private color function and SVG bit lookup table had no consumers and were removed.

## 005 · Keep option values available during diagnostics

A lazy parser loaded method-specific choices after looking at the command line. It passed the targeted suite but interpreted `-- construct --help` differently from argparse. A small dependency-free `choices` module removes that second interpretation. Its tuples supply the CLI, validators and wizard. The latter copies lists into its public interview format. Imports of the old constants in the method and profile modules remain valid. The existing ontology owns Spare modes. Complete metadata, styling, free-form inputs and per-command defaults stay with their consumers.

Both health commands need the same ordered fields, aliases and error messages. The validator owns the existing description limit. A local helper projects its result for both commands. Their different checks of assets, live construction and installed providers stay separate. No runtime frontmatter, policy, schema or release setting changed.
