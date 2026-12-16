"""Ordered choices shared by the parser, wizard and engine validators.

Keep this module independent of the engine. The CLI must be able to
report a missing method or provider before it can import that code.
"""

WIZARD_PATHS = ("quick", "full")
FORGE_MODES = ("creative", "practice")
CAPSULE_PROOFS = ("commitment", "zk-knowledge")
PROOF_MODES = ("none", *CAPSULE_PROOFS, "zk-forge")
KDF_ALGORITHMS = ("argon2id", "pbkdf2-sha256")
KDF_CHOICES = ("auto", *KDF_ALGORITHMS)

# Stable Chaldean order: Saturn 3 … Luna 9
PLANET_ORDER: tuple[str, ...] = (
    "saturn",
    "jupiter",
    "mars",
    "sol",
    "venus",
    "mercury",
    "luna",
)

KAMEA_ENCODINGS: dict[str, str] = {
    "hebrew_gematria": "Hebrew letter gematria + reduction into square (historical default for name paths)",
    "latin_extended": "Latin A=1..Z=26 with reduction into square (modern adaptation)",
    "latin_mod9_v1": "Legacy 1–9 digital mapping (compatibility; not full Agrippan fidelity)",
}

SEAL_KINDS = ("traditional_seal", "intelligence_character", "spirit_character")
GEOMETRY_MODES = ("auto", "plate", "name_on_kamea", "reconstruction")

SURFACES = (
    "phone_lock",
    "phone_home",
    "tablet",
    "desktop",
    "desktop_ultrawide",
)

WALLPAPER_MODES = ("stealth", "ambient", "focus", "ritual", "immersive")
INTENSITIES = ("subtle", "balanced", "strong")
PLACEMENTS = (
    "center",
    "upper_third",
    "lower_third",
    "left_field",
    "right_field",
    "custom",
)

DEFAULT_SURFACES = ("phone_lock", "phone_home", "desktop")
