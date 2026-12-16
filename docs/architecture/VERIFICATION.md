# Verification record

## Environment and repeatable checks

Local work only on `governance/canonical-owners`, starting at `Zero-State-LLC/Sigil-Forge` main `f135b17d6bbbc4c98c7d09b6b02152459f333511`. The personal copy is archived. No publishing, repository setting changes or remote CI runs.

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
