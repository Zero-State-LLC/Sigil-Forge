# Verification record

## Environment and repeatable checks

The first four batches were tested locally on `governance/canonical-owners`, starting at `Zero-State-LLC/Sigil-Forge` main `f135b17d6bbbc4c98c7d09b6b02152459f333511`. [PR #60](https://github.com/Zero-State-LLC/Sigil-Forge/pull/60) maps those local commits to the published trees and records hosted results.

The baseline used Windows CPython 3.13.18 with pinned development and optional packages. The sandbox denies WSL and the shared-object initialization needed by Git Bash and Cygwin. Installer, symbolic link, FIFO, shell and POSIX-mode assertions therefore run in local QEMU guests with no network interface. These use Linux 6.12, Alpine 3.22, Python 3.12.16, Bash and Git. Other tests use native Windows and the optional libraries. [Exact pytest commands](COMMANDS.md) cover every collected ID. Times are elapsed measurements for each invocation, with concurrent jobs and different platforms. They cannot establish a speedup.

The pinned nargo 1.0.0 and bb 6.0.0 Linux archives matched both SHA-256 values in `scripts/install-noir-toolchain.sh`. The guest used a local copy of the first 16 MiB of the compressed Aztec BN254 reference string (SHA-256 `1d03ebeb73e1a6d426e44a2ccc88b04125ca185ab9d1679817380502a723fa80`). The offline proof run requires Noir and covers all ten cases initially skipped on Windows. Test credentials and prover witnesses stay outside version control.

The following commands run after each batch. `$RUN` is a fresh scratch directory, `$REPO` the checkout and `$FIXTURE` the single directory the construct command creates under `$RUN/fixture`. The wheel checks run from outside the checkout using the fresh environment. Its Python files are also compared byte for byte with every source file. The package has no installed data tree, so the final wheel probe supplies the documented data root.

```sh
python -m ruff check .
python -m mypy --ignore-missing-imports --python-version 3.10 src/sigil_forge
git diff --check
python scripts/set_version.py --check
python scripts/validate_hermes_skill.py
python scripts/sigil_forge.py check
python scripts/sigil_forge.py doctor
python scripts/sigil_forge.py eval
python -m build --no-isolation --outdir "$RUN/dist"
uv venv --python "$PYTHON" "$RUN/venue"
uv pip install --python "$RUN/venue/Scripts/python.exe" --no-deps "$RUN/dist/sigil_forge-0.19.0-py3-none-any.whl"
"$RUN/venue/Scripts/python.exe" -c 'import sigil_forge.cli, sigil_forge.construct'
"$RUN/venue/Scripts/sigil-forge.exe" --help
SIGIL_FORGE_HOME="$REPO" "$RUN/venue/Scripts/sigil-forge.exe" check
python scripts/sigil_forge.py construct --intent "I maintain calm focus" --out "$RUN/fixture" --wallpaper --surface phone_lock --embed sf11
python scripts/sigil_forge.py verify "$FIXTURE/wallpaper/phone-lock.png"
python scripts/sigil_forge.py inspect "$FIXTURE/wallpaper/phone-lock.png"
python scripts/sigil_forge.py verify "$FIXTURE/glyph.svg"
python scripts/sigil_forge.py verify-root "$FIXTURE"
bash -n install.sh && bash install.sh --dry-run
```

## 1 · Typed reports and exact artifact I/O

**Observed before changes.** `python -m pytest -q -ra` on native Windows took 155.78 s with 642 passed, 73 failed, 34 skipped and 21 passing subtests. Failures included POSIX process and path assumptions, missing symlink privilege, shell startup, newline expansion and truncated binary reads. The same build command took 16.65 s. Ruff was clean. The type command found 30 diagnostics in nine of 66 modules. No pre-existing test assertion was relaxed.

```sh
python -m pytest -q tests/test_artifact_io.py tests/test_wallpaper_providers.py::test_procedural_background_provenance tests/test_construct_verify.py::test_construct_packet_fields_and_channels tests/test_stego_svg.py::test_all_four_channels_reported tests/test_state_isolation.py --tb=short
python -m pytest -q tests/test_aes_gcm_backend.py::test_dispatcher_annotations_resolve_without_optional_libraries --tb=short
python3 -m pytest -q tests/test_standalone_install.py::test_root_and_direct_children_keep_their_canonical_target --tb=short --color=no
python -m pytest -q tests/test_architecture.py tests/test_artifact_io.py tests/test_storyboard.py::test_board_writes_a_sheet_and_a_root --tb=short
git grep -n -E '(^|[^a-zA-Z0-9_])(_ch|_status|_merge_channels|_use_library)\(' -- src
```

- The first baseline failed both byte readers and the private-text translation example. Eight other cases passed. The Windows PNG signature read back as `89504e470a`. The scoped fix now tests exact sheet writes separately from native text. The original platform-specific rebuilt-sheet test encountered a second Windows failure and was stopped on that host. Its Linux run passed. Windows compatibility is pinned for uniformly CRLF-terminated legacy sheets only.
- Both provider candidates preserved the baseline results in their targeted tests. Independent comparisons against `f135b17` covered 256 fallback combinations for the chosen option and 960 for the alternative. Review caught duplicated SVG ordering, an overly broad newline change and an annotation that failed without optional packages. The isolated annotation test reproduced `NameError` before the fix. The reviewer rechecked the fixes and found no blocker.
- Linux exposed `//repo` when checking the source tree and `///` when checking root. The new test failed against the original join. The revised join passes the existing refusal tests and the direct-child regression.
- In a separate worktree, restoring the old provider, proof registry, byte readers, duplicate report constructor, per-tree state allocation and text-mode sheet output produced seven failures in ten tests and ten type errors. Restoring the migration gave ten passes and zero type errors. The final grep found no old references.
- The 35 report creation calls, two ordering paths, four procedural render branches and two bounded reads now use their respective owners. The root-state guard rejects a second allocation.

**Observed after review.** 764 unique tests passed. The 19 groups took 108.17 s with 754 passes, 21 passing subtests and 10 optional skips. Four real-tool groups took 155.75 s and returned 6 + 3 + 1 + 1 passes, including the repeated installation guard. Every skipped case ran with real proofs. The full type check passed 67 modules. Ruff, diff, version, frontmatter, Bash syntax and dry run passed. The sdist and wheel built in 13.24 s. The installed wheel passed offline checks. All 18 evals passed. The generated 71,035-byte wallpaper verified, inspected and matched the run, including verification of the glyph and root. Its SHA-256 was `d61e141132170a92eaa7117482533a21d84969a94b638a32cc87f744ae29ca3b`.

## 2 · Carriers and digests

**Observed baseline at `75b9bcf`.** The first command below passed 49 tests in 16.74 s. The same selection passed with both alternatives in detached worktrees (14.40 and 12.55 s). The first architecture check failed on the original lazy import cycle, repeated domain strings and missing shared hash owner.

```sh
python -m pytest -q tests/test_carrier_contracts.py tests/test_sf11_inspect.py tests/test_wallpaper_vault.py tests/test_png_stats.py tests/test_proof_of_intent.py tests/test_crypto_digest.py tests/test_standalone.py --tb=short
python -m pytest -q tests/test_architecture.py --tb=short
python -m pytest -q tests/test_carrier_contracts.py::test_public_binding_accepts_the_original_file_adapter --tb=short
python -m pytest -q tests/test_architecture.py tests/test_carrier_contracts.py --tb=short
python tests/test_architecture.py
git grep -nE '(_forge_version|_hex32|_header)\(|_HEADERS\b|from sigil_forge.wallpaper.vault import (probe_png_public|unpack_sf12|SF12_MAGIC)' -- src
```

- The in-place envelope option matched 3,822 original result lines. The second comparison covered 4,074 cases for both options. Two scratch launches omitted a required mode argument and stopped at `IndexError`. The independent candidate run used `python carrier_b_diff.py check` with the recorded baseline. The reviewer independently compared another 2,625 cases and confirmed fresh imports did not load the wallpaper package.
- Review found a file adapter that previously supplied a string path without implementing the filesystem protocol. The new adapter test returned `None` until the string conversion was restored. Reintroducing the lazy cycle, a duplicate domain label, a second streaming loop, a shadow public probe and the adapter regression gave ten failures in 19 checks. Restoring the implementation passed all 19. No obsolete core import or helper reference remains. The live graph has 67 nodes, 169 edges and no cycle.
- The first grouped run took 155.38 s. Five guest launches exhausted host commit capacity before running tests. After reducing guest memory, the next run took 136.52 s and completed those groups. A guest timer failed to initialize for the 15-test proof stand-in group, which had passed in the first run. Identical collection and argument manifests were checked across the two runs. Together all 19 groups passed, with 769 passes, 21 subtests and ten optional skips. The pinned proof checks then covered all ten and the toolchain guard in 183.85 s. All 779 distinct tests passed. These were overlapping local runs, not a hosted matrix run.
- The common checks passed including mypy over 67 files, all 18 evals and the standalone wheel probe. Build time was 23.34 s. The verified 71,029-byte wallpaper had SHA-256 `5b1c2d84cf87159adc0cd0cc308ae68f9c8373324b8dbd20e544f99f0b19c31d`. Individual roots depend on per-run randomness.

## 3 · Geometry and rasterization

**Baseline at `5c8e352`.** The 56-test selection passed before (6.37 s), with the cell scan and pixel iterator (6.32 s) and with the local index and drawing function (6.23 s). Ten new geometric baselines also passed on the original. The new one-pass test first recorded two render calls. Both the PNG intermediate and direct RGB options passed the 27-test construct selection. Independent comparison covered 216 primary, auxiliary and SVG fallback cases, including non-finite coordinates. No PNG byte or channel differences were found.

```sh
python -m pytest -q tests/test_kamea.py tests/test_method_corpus.py tests/test_plate_strokes.py tests/test_planetary_corpus.py tests/test_fuse_svg.py tests/test_wallpaper.py tests/test_wallpaper_speed.py tests/test_v05_remaining.py::test_kamea_goldens_match_engine --tb=short
python -m pytest -q tests/test_geometry_contracts.py tests/test_construct_verify.py tests/test_v02_features.py tests/test_v03_channels_ledger.py --tb=short
python -m pytest -q tests/test_architecture.py tests/test_geometry_contracts.py --tb=short
git grep -n -E '\b(_bresenham|_find_cell|_hash_color|_CHANNEL_BITS)\b' -- src
```

The final combination and both candidates each matched the 5,967 baseline lines (SHA-256 `8874c20ccca3a3f0d54be9280a9cb2b03976ca6909df2d53711989d70945ee0b`). The scratch driver `python geometry_a_check.py CHECKOUT` covered every square, encoding, seal role and geometry mode, damaged matrices, 4,096 directed lines and 1,440 composites. The persistent tests cover the directed grid, clipping, opacity, glow, caller-specific missing cells, mutable output isolation and raster failure paths. Review narrowed the line-walker check to the doubled-error calculation. Reintroducing the old projection, walker and double render failed three cases. The restored run passed all 25 and the grep found no obsolete references.

Paired local benchmark using `python geometry_a_bench.py BASELINE CHECKOUT`. Eight rounds alternated implementation order and asserted output equality. These timings describe this machine under concurrent load. Index creation adds work to very short paths. The one-letter Luna probe took 12.99 µs versus 4.50 µs for the scan. A 96-letter path took 58.72 µs versus 271.41 µs.

| Work per call | Calls per round | Baseline median ms | Final median ms |
|---|---:|---:|---:|
| All seven successive paths | 50 | 0.9196 | 0.0918 |
| Luna layout, 256 square, RGB | 12 | 12.9549 | 3.2138 |
| Same layout, PNG | 3 | 39.3435 | 28.2033 |
| 512 × 320 composite with glow | 4 | 27.1569 | 26.1496 |

**Observed after review.** The 19 groups completed in 132.07 s with 784 passes and ten optional skips. All ten real proofs and the availability guard passed in 195.46 s. The last Windows core group passed 309 cases in 64.40 s after the geometry guard split, bringing the total to 795 tested IDs. Ruff and mypy passed over the full tree and 67 engine files respectively. Version, validator, dry run, installed wheel, 18 evals, live construction and verification passed. Build took 17.76 s. Wallpaper SHA-256 was `f97ef54bd76c7f406209d1eb7d8ddb872178ab1fc594fdaa400e576ae5f9229e`.

## 4 · Operator contracts

**Baseline at `a600bf9`.** The 34-test selection passed in 10.54 s. The lazy parser and the shared vocabulary passed in 10.58 and 10.28 s respectively. The final combined implementation passed in 10.14 s. Five additional operator fixtures passed before the changes. With a simulated validator limit of 55 and a 56-character description, both original health commands reported a failed contract and a valid length. Both tests failed as intended. The actual 60-character contract is unchanged.

```sh
python -m pytest -q tests/test_cli_help.py tests/test_check.py tests/test_wizard.py tests/test_versioning.py::test_wizard_offers_only_spare_modes_the_engine_accepts tests/test_hermes_packaging.py::test_doctor_packaging_and_providers tests/test_hermes_packaging.py::test_check_reports_hermes_and_poi_ok tests/test_v05_remaining.py::test_negative_check_missing_schema --tb=short
python -m pytest -q tests/test_operator_contracts.py --tb=short
python -m pytest -q tests/test_operator_contracts.py::test_description_follows_the_validator_limit tests/test_paths.py::test_skill_root_contains_scripts --tb=short
python -m pytest -q tests/test_architecture.py tests/test_operator_contracts.py tests/test_paths.py::test_skill_root_contains_scripts --tb=short
python tests/test_architecture.py
git grep -nE 'description_chars <= 60|choices=\("stealth"|choices=\("hebrew_gematria"|"choices": \["hebrew_gematria"' -- src
```

The scratch driver `python operators.py OUTPUT.json` compared help, invalid flags, interview scripts, defaults, stdout, stderr and return codes. The chosen version and the final integration both matched all 90 original captures, SHA-256 `d495675dc34240ba561d847579c16fbe4de6d0238adbd6c8a192090f3715416f`. The lazy parser differed on one case. A copy without kamea still printed help and returned machine-readable errors from check and doctor. Independent stdlib-only review compared 23 parser snapshots, two wizard scripts, 768 answer combinations and seven health scenarios without a mismatch. Imports loaded neither wallpaper nor optional packages.

Reinstating the old CLI and wizard and hiding the entry script in the disposable checkout failed five of 21 checks. Restoring the migration passed all 21. The source search found no old matches. There are 17 migrated uses in the CLI including two health projections, 21 wizard uses, four construction decisions and five other engine uses. Counts throughout this record refer to consuming sites. Re-exported names and imports are excluded.

**Observed after review.** All 19 groups passed in 114.13 s with 794 passes, 21 passing subtests and ten optional skips. The four offline proof groups ran the ten skipped cases and a repeated availability guard in 168.92 s (6 + 3 + 1 + 1 passes). All 804 distinct tests have passing results. The Windows-only baseline is still subject to the limitations in the [task pool](TASKS.md). Ruff, mypy over 68 modules, version, frontmatter, diff, Bash preview, check, doctor, 18 evals and clean wheel checks passed. The source and wheel build took 13.70 s. The CLI produced a 71,014-byte wallpaper with SHA-256 `163a3fb7db33ffd3f958a1e45fef5e13da3e511a8c160274c76b42e0891814cf`. Inspection and verification succeeded for the wallpaper, and the glyph and root verified.

## Counting migrations

- Batch 1 counts 35 constructions, two ordering paths, four fallback branches and two descriptor reads.
- Batch 2 counts nine file hashes, two spec hashes, three version reads, two public inspections, two framing paths, one statistics header reader and one artifact domain label.
- Batch 3 counts three cell projections, three square order reads, the opaque, stroke and glow paths, and the initial render.
- Batch 4 counts 47 operator and validation sites as detailed above.

## Windows follow-up

**Baseline at `1a38002`.** Native Windows with CPython 3.13.18 read `VERSION` back with CRLF after a round trip on an LF checkout. The rebuilt test sheet passed on the same machine because the reader recognizes historical Windows line endings. Requiring the same file to verify without legacy conversion reproduced the problem. The actual production builder already wrote the correct bytes.

```sh
python -m pytest -q tests/test_versioning.py tests/test_storyboard.py tests/test_artifact_io.py --tb=short -rs
python -m pytest -q tests/test_versioning.py::test_version_edits_preserve_source_bytes tests/test_storyboard.py::test_rebuilt_sheet_verifies_without_legacy_newline_conversion tests/test_storyboard.py::test_successful_rebuild_replaces_a_legacy_sheet_byte_for_byte --tb=short
python -m pytest -q tests/test_versioning.py tests/test_artifact_io.py tests/test_png_stats.py tests/test_storyboard.py::test_rebuilt_sheet_verifies_without_legacy_newline_conversion tests/test_storyboard.py::test_successful_rebuild_replaces_a_legacy_sheet_byte_for_byte tests/test_storyboard.py::test_expected_root_is_what_ties_a_board_to_its_author tests/test_storyboard.py::test_board_writes_a_sheet_and_a_root tests/test_storyboard.py::test_failed_rebuild_keeps_the_earlier_board tests/test_storyboard.py::test_rollback_never_removes_a_run_folder_that_was_already_there tests/test_storyboard.py::test_a_sheet_with_anything_extra_does_not_verify --tb=short
python -m pytest -q tests/test_artifact_io.py tests/test_png_stats.py tests/test_versioning.py tests/test_storyboard.py
```

- The first command on the baseline reported 98 passes, three failures and two platform skips. The two failures unrelated to versioning occurred while creating links on a host without symlink privilege (WinError 1314). The Windows CI command above includes both tests. POSIX permissions and FIFOs remain Linux checks.
- The first five new cases exposed four failures before the fix and passed after it. The successful rebuild test passed on the baseline. Independent review found two more cases, bare CR and a damaged version marker. Both failed on the intermediate patch and passed after the correction. The final targeted Windows selection passed 43 checks, including the original rollback and expected-root assertions.
- For a transfer check, the Windows CLI built the same three-frame board twice. The test helper also built a two-frame sheet from those runs. The files were transferred unchanged into the offline Linux guest. Both platforms verified each sheet with `python scripts/sigil_forge.py storyboard-verify "$SHEET" --expect-root "$ROOT"` and its matching root. The shortened sheet failed against the three-frame root. Matching SHA-256 values were `64e04ab64e3f14c43e75659c0eea867690a56c5ef219e9bafed1c4c7396b7c0b` and `e213d1428247f3320924f9150c805d177cee588182d0377e51cfcc1c28d406c0` respectively.
- In disposable copies of all seven release files, `python scripts/set_version.py 10.20.30`, `python scripts/set_version.py --check` and `python scripts/set_version.py 0.19.0` restored each byte with LF, CRLF, CR and mixed endings without a final newline. Removing the mandatory integration marker caused the preflight to abort before writing anything.

**Full local verification.** The batch 4 [group commands](COMMANDS.md) collected 811 distinct tests. All 19 groups passed in 121.17 s, with 801 passes, 21 passing subtests and ten optional skips. Four offline proof groups covered the ten skipped cases and the availability guard in 177.29 s. Ruff, mypy over 68 modules, version and frontmatter checks, Bash preview, the 18 evaluations and the installed wheel passed. The build took 35.02 s. The generated wallpaper, glyph and root verified. No release number changed.
