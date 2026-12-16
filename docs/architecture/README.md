# Sigil-Forge ownership map

Start with [the runtime contract](../../SKILL.md), [the design](../superpowers/specs/2026-08-07-sigil-forge-design.md) and the [decision log](DECISIONS.md).
The August design describes the first packet-focused release. The current product is the wallpaper. The operator keeps the packet, capsule and private method detail.

| Area | Owner and entry point | Data, lifetime and boundaries |
|---|---|---|
| Operator interaction | `cli.main`, `wizard` step runner | Script, module and console entry points converge on the CLI. `choices` supplies ordered values to parsers and validators. `validate_hermes_skill` owns the agent contract limits. Wizard sessions persist cleaned answers. Public help, machine JSON, stderr and exit codes are contracts. The host owns conversation. |
| Eligibility | `normalize.normalize_intent`, `safety.check_intent`, `ontology`, `policy_lint` | Gate construction before writing. Tone, refusal, exclusion and efficacy checks have different responsibilities. |
| Glyph | `forge_core.compute_forge` → `fuse.build_layout` | Config and normalized intent produce deterministic geometry. `spare`, `kamea`, `rose_cross`, `bind_runes`, `phonetic` retain their distinct methods. `planetary_seals` selects plates, names or reconstructions. `planetary_corpus` and `plate_strokes` cache read-only reference data per process. |
| Assembly | `construct.run`, `channels.merge_channels`, `packet.build_packet` | Claim a new run directory, stage files, validate, promote, then log the receipt. A failed construction owns only its staging area and its empty claim. |
| Representations | `svg_export`, `layout_raster`, `raster_svg`, `stego_svg`, `stego_png`, `stego_envelope` | Layout is the master. Renderers, optional conversion, SVG channels, RGB carrier and wire versions are separate responsibilities. `prompt_polish` describes permissible presentation changes. |
| Identity and disclosures | `crypto_payload`, `crypto_domains`, `derivation`, `commitment`, `intent_capsule`, `artifact_root`, `forge_manifest` | Public digests and roots differ from private witness, nonce and method detail. Preserve domain-specific canonical bytes. `aes_gcm` selects the optional library or the built-in compatibility backend at call time. |
| Evidence | `proofs.base.ProofProvider`, `proofs.registry`, `proofs.manifest`, `proofs.verify_run` | None, local knowledge, Noir and optional risc0 providers have distinct availability and verification semantics. `proofs.zk_commit` binds the preimage used by `zk/noir`. Local tooling owns its work directory. |
| Wallpaper | `wallpaper.pipeline.build_wallpaper` | Profiles and safe zones constrain the spec. Seed, prompt, host-file or operator-command provider, composite, embed, vault and verification produce the deliverable and receipt. Keep host commands opt-in. Strict requests fail when no usable source exists. |
| Validation | `verify.run`, `inspect_artifact.inspect_path`, `png_stats.analyze_png`, `storyboard` | Read bounded data via `safe_io`. Public inspection, integrity, descriptive statistics and expected-root checks answer different questions. A board owns ordered frame references, an index and a canonical SVG sheet. |
| Persistent state | `paths`, `receipt`, `wizard` | Resolve installation separately from operator state. Runs, sessions and append-only logs belong to the operator. Ledger entries remain proposed. Only explicit human promotion appends local proposals. |
| Delivery | `install.sh`, `scripts/install_transaction.py`, `validate_hermes_skill`, `scripts/set_version.py` | The installer validates targets and stages activation. `VERSION` drives release metadata. A wheel still needs a full skill tree for data. `schemas/` owns wire contracts. The Grok integration calls the same CLI. |
| Site and engineering | `docs/index.html`, `docs/tokens.css`, `docs/site.css`, `pyproject.toml`, `ruff.toml`, `.github/workflows/` | Site presentation is independent of glyph and wallpaper profiles. Setuptools owns distribution. Pytest runs both test roots. CI checks optional and stdlib paths. |

## Where settings live

- `paths` resolves the engine data root from the configured aliases, then Hermes or marker discovery. State precedence is `SIGIL_FORGE_STATE_DIR`, configured home plus `state`, then Hermes state. `receipt` owns explicit receipt, ledger and proposal overrides.
- `construct.resolve_passphrase` resolves explicit and environment inputs. `aes_gcm` owns backend selection. `wallpaper.providers` owns `SIGIL_FORGE_BG_COMMAND`. The CLI alone interprets debug traceback policy.
- There is no remote account service or database. Directory modes, bounded reads, passphrases and operator confirmation govern local access. Run-id collision retries differ from provider fallback. Receipt logging happens after promotion. The host supplies any external images.

## Change history and evidence

PR #14 hardened installation and reads. The packaging intent retained both script shims. PR #36 separated Noir execution and verification. PR #43 added ordered board commitments. PR #47 split public and private manifests. PR #52 pinned wallpaper output while accelerating synthesis. See [verification](VERIFICATION.md) and the [task pool](TASKS.md).

## Dependency graph

Run `python tests/test_architecture.py` to print every engine module with its outgoing edges and leaves. The graph includes direct imports inside functions, relative imports and explicit package re-exports. The CLI's dynamic health probes, third-party libraries and implicit package initialization are outside the static edge count. The suite also imports the four core entry points in a clean, stdlib-only process to catch accidental eager loading.

```text
scripts / console / __main__ -> cli
cli + wizard + validators -> choices
cli -> wizard -> construct -> forge_core -> fuse -> craft methods
cli -> storyboard -> construct
construct -> channels / packet / receipt / proofs / manifests / artifact_root
cli + wizard -> wallpaper.pipeline -> spec / providers / composite / embed / verify_wallpaper
wallpaper.embed -> wallpaper.vault -> stego_envelope -> stego_png
verify + inspect_artifact + png_stats -> stego_envelope
file consumers -> paths (local digests) or safe_io (bounded untrusted reads)
```

The original 66 modules had 165 direct edges, with a two-way import between the wire dispatcher and wallpaper vault. The first batch added a neutral report owner. The second removed the cycle. The core no longer imports wallpaper. After the choices migration the graph has 68 modules, 184 direct edges and no cycles. The additional leaf makes the operator vocabulary explicit.
