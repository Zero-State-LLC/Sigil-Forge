from __future__ import annotations

import hashlib
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


_ROOT_ENV = ("SIGIL_FORGE_HOME", "SIGIL_FORGE_ROOT", "SIGIL_FORGE_DIR", "SIGIL_FORGE_SKILL_DIR")


def _first_set(names: tuple[str, ...]) -> str | None:
    for name in names:
        value = os.environ.get(name)
        if value:
            return value
    return None


def configured_root() -> Path | None:
    """Raw root named by the environment, or None.

    First set of ``_ROOT_ENV`` wins, then ``HERMES_SKILL_DIR``. This is the
    configured value only; it is not validated as an install root. Use
    ``skill_root()`` for the directory that actually holds the install data.
    """
    value = _first_set(_ROOT_ENV) or os.environ.get("HERMES_SKILL_DIR")
    if value:
        return Path(value).expanduser().resolve()
    return None


def _is_install_root(p: Path) -> bool:
    """True when ``p`` holds both ``SKILL.md`` and ``VERSION`` (an install tree)."""
    return (p / "SKILL.md").is_file() and (p / "VERSION").is_file()


def _find_install_root(start: Path) -> Path | None:
    """First of ``start`` and its parents that is an install root, else None."""
    for candidate in (start, *start.parents):
        if _is_install_root(candidate):
            return candidate
    return None


def skill_root() -> Path:
    """Directory holding the install data (``schemas/``, ``references/``, ``VERSION``).

    Resolution order:

    1. The first set ``SIGIL_FORGE_*`` root variable, but only if it is a real
       install root (``SKILL.md`` and ``VERSION`` present). Otherwise it names a
       state home only (see ``default_state_root``) and resolution continues.
    2. ``HERMES_SKILL_DIR`` if set: authoritative, no marker check (tests and
       the installer point it at partial trees on purpose).
    3. Walk up from this file to the first directory that is an install root.
    4. Fallback: the directory above ``src/`` (``src/sigil_forge/paths.py``
       sits two levels below it).
    """
    value = _first_set(_ROOT_ENV)
    if value:
        candidate = Path(value).expanduser().resolve()
        if _is_install_root(candidate):
            return candidate
    hermes = os.environ.get("HERMES_SKILL_DIR")
    if hermes:
        return Path(hermes).expanduser().resolve()
    here = Path(__file__).resolve()
    return _find_install_root(here.parent) or here.parents[2]


def forge_version() -> str:
    """Version recorded in artifacts when a data tree is present."""
    marker = skill_root() / "VERSION"
    if marker.is_file():
        return marker.read_text(encoding="utf-8").strip() or "0.0.0"
    return "0.0.0"


def file_digest(path: Path | str) -> str:
    """Stream an existing local file without loading it all into memory."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def default_state_root() -> Path:
    """Where private state (products, wizard sessions) lives.

    Order: ``SIGIL_FORGE_STATE_DIR``; then ``<root>/state`` when one of the
    ``SIGIL_FORGE_*`` root variables is set (``HERMES_SKILL_DIR`` alone does
    not count); otherwise the long-standing default
    ``(HERMES_HOME or ~/.hermes)/state/sigil-forge``. With none of the new
    variables set, behaviour is identical to earlier releases.
    """
    state = os.environ.get("SIGIL_FORGE_STATE_DIR")
    if state:
        return Path(state).expanduser().resolve()
    root = _first_set(_ROOT_ENV)
    if root:
        return Path(root).expanduser().resolve() / "state"
    home = Path(os.environ.get("HERMES_HOME") or str(Path.home() / ".hermes"))
    return home.expanduser().resolve() / "state" / "sigil-forge"


def default_session_dir() -> Path:
    return default_state_root() / "wizard-sessions"


def default_out_dir() -> Path:
    return default_state_root() / "products"


def make_run_id(digest_hex: str, when: datetime | None = None) -> str:
    ts = (when or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    prefix = (digest_hex or "0" * 8)[:8].lower()
    return f"{ts}-{prefix}"


def run_dir(out_root: Path, run_id: str) -> Path:
    return Path(out_root) / run_id


def ensure_private_dir(path: Path) -> Path:
    """Create ``path`` for private state; directories this call creates are 0700.

    Existing directories keep their mode: an operator-chosen location is theirs.
    """
    path = Path(path)
    for p in reversed((path, *path.parents)):
        if p.is_dir():
            continue
        try:
            os.mkdir(p, 0o700)
        except FileExistsError:
            continue  # existing or concurrently created: leave its mode alone
        try:
            os.chmod(p, 0o700)
        except OSError:
            pass
    if not path.is_dir():
        raise NotADirectoryError(str(path))
    return path


def write_private_text(path: Path, text: str) -> None:
    """Write UTF-8 using the same native newlines as a text-mode file."""
    write_private_bytes(path, text.replace("\n", os.linesep).encode("utf-8"))


def write_private_bytes(path: Path, data: bytes) -> None:
    """Atomically write exact bytes to a file only the owner can read (0600)."""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
