from __future__ import annotations

from .colour_design_system import C, _section, color
from .optional_deps import HAVE_ARGON2, HAVE_BCRYPT

# ═══════════════════════════════════════════════════════════════
# KDF MENU HELPER
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

KDF_INFO: dict = {
    "1": ("PBKDF2-SHA256",  "NIST SP 800-132  ·  built-in",          True),
    "2": ("PBKDF2-SHA512",  "NIST SHA-512 variant  ·  built-in",      True),
    "3": ("scrypt",         "Memory-hard  ·  built-in",               True),
    "4": ("bcrypt",         "Adaptive  ·  pip install bcrypt",        HAVE_BCRYPT),
    "5": ("Argon2id",       "PHC winner  ·  pip install argon2-cffi", HAVE_ARGON2),
    "6": ("HKDF-SHA256",    "RFC 5869 extract-expand  ·  built-in",   True),
}

def _show_kdf_menu() -> None:
    _section("KDF ALGORITHM")
    for k, (name, note, avail) in KDF_INFO.items():
        avail_s = (color("✔ available", C.GREEN)
                   if avail
                   else color("✘ not installed", C.DIM))
        print(
            f"  {color(k, C.MAGENTA)}"
            f"  {color(name, C.WHITE):<18}"
            f"  {avail_s:<28}"
            f"  {color(note, C.DIM)}"
        )
    print()
