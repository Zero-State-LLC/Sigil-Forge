# Tests must never write to the operator's real state (issue #33). Every
# construct call appends a receipt to the default log, so give the whole
# session a throwaway state root. A test that needs a different one sets or
# removes SIGIL_FORGE_STATE_DIR itself (monkeypatch restores this value).
import atexit
import os
import shutil
import tempfile

_state = tempfile.mkdtemp(prefix="sigil-forge-test-state-")
atexit.register(shutil.rmtree, _state, ignore_errors=True)
os.environ["SIGIL_FORGE_STATE_DIR"] = _state
# A passphrase or command left in the developer's shell would change what
# construct does (sealing, proofs, backgrounds) and fail unrelated tests.
for _name in (
    "SIGIL_FORGE_RECEIPTS",
    "SIGIL_FORGE_LEDGER",
    "SIGIL_FORGE_CANON_PROPOSALS",
    "SIGIL_FORGE_PASSPHRASE",
    "SIGIL_FORGE_BG_COMMAND",
    "SIGIL_FORGE_AES_BACKEND",
):
    os.environ.pop(_name, None)
