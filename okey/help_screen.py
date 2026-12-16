from __future__ import annotations

import re

from .banner import show_banner
from .colour_design_system import C, _err, _info, _ok, _warn, color, pause
from .input_helpers import _ask

# ═══════════════════════════════════════════════════════════════
# HELP
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def show_help() -> None:
    show_banner()
    print(color("""
  ╔════════════════════════════════════════════════════════════╗
  ║                    OKey — HELP                             ║
  ╠════════════════════════════════════════════════════════════╣
  ║                                                            ║
  ║  ┌─ WHAT IS A KDF?                                         ║
  ║  │  Key Derivation Function — transforms a password        ║
  ║  │  into a fixed-length cryptographic key. Designed        ║
  ║  │  to be intentionally slow / memory-hard to resist       ║
  ║  │  brute-force and GPU-accelerated attacks.               ║
  ║                                                            ║
  ║  ┌─ MODULES                                                ║
  ║  │  1  Derive Key         password → derived key           ║
  ║  │  2  Password Strength  entropy + rules + crack time     ║
  ║  │  3  Verify Hash        timing-safe password check       ║
  ║  │  4  Benchmark          measure KDF speed on machine     ║
  ║  │  5  Salt Generator     CSPRNG salts / keys / IVs        ║
  ║  │  6  HMAC Sign/Verify   message authentication tags      ║
  ║  │  7  Password Generator secure random passwords          ║
  ║  │  8  Import & Inspect   load saved JSON bundles          ║
  ║                                                            ║
  ║  ┌─ KDF ALGORITHMS                                         ║
  ║  │  PBKDF2-SHA256   NIST SP 800-132  built-in              ║
  ║  │  PBKDF2-SHA512   NIST variant     built-in              ║
  ║  │  scrypt          memory-hard      built-in              ║
  ║  │  bcrypt          adaptive         pip install bcrypt    ║
  ║  │  Argon2id        PHC winner 2015  pip argon2-cffi       ║
  ║                                                            ║
  ║  ┌─ RECOMMENDED PARAMETERS (2026)                          ║
  ║  │  PBKDF2-SHA256   600,000 iterations                     ║
  ║  │  scrypt          N=2^17 r=8 p=1                         ║
  ║  │  bcrypt          cost=12–14                             ║
  ║  │  Argon2id        t=3 m=64MB p=4                         ║
  ║                                                            ║
  ║  ┌─ STRENGTH THRESHOLDS (offline at 10B guesses/sec)       ║
  ║  │  < 28 bits   VERY WEAK   cracked instantly              ║
  ║  │  < 36 bits   WEAK        cracked in seconds             ║
  ║  │  < 50 bits   MODERATE    cracked in hours               ║
  ║  │  < 64 bits   STRONG      years at 10B/s                 ║
  ║  │  ≥ 80 bits   EXCELLENT   centuries                      ║
  ║                                                            ║
  ║  ┌─ OUTPUT                                                  ║
  ║  │  okey_output/  — JSON key bundles                       ║
  ║  │  okey_logs/    — audit log (okey.log)                   ║
  ║                                                            ║
  ║  ┌─ OPTIONAL DEPENDENCIES                                   ║
  ║  │  pip install bcrypt argon2-cffi pyperclip               ║
  ╚════════════════════════════════════════════════════════════╝
""", C.CYAN))
    pause()



def identify_passhash(h: str) -> list:
    """Heuristic identification of common password-hash encodings (NEW v1.1)."""
    h = h.strip()
    hits = []
    if h.startswith(("$2a$", "$2b$", "$2y$")):
        hits.append(("bcrypt", "modular crypt format"))
    if h.startswith(("$argon2id$", "$argon2i$", "$argon2d$")):
        hits.append(("argon2", "PHC string format"))
    if h.startswith("$6$"):
        hits.append(("sha512crypt", "Unix modular crypt"))
    if h.startswith("$5$"):
        hits.append(("sha256crypt", "Unix modular crypt"))
    if h.startswith("$1$"):
        hits.append(("md5crypt", "legacy Unix crypt"))
    if h.startswith("$y$"):
        hits.append(("yescrypt", "modern Unix crypt"))
    if h.startswith("pbkdf2:"):
        hits.append(("pbkdf2", "passlib / custom scheme"))
    if h.startswith("scrypt:"):
        hits.append(("scrypt", "passlib / custom scheme"))
    if h.startswith(("pbkdf2_sha256$", "pbkdf2_sha1$")):
        hits.append(("django-pbkdf2", "Django password hash"))
    if h.startswith(("bcrypt$", "bcrypt_sha256$")):
        hits.append(("django-bcrypt", "Django bcrypt"))
    if re.fullmatch(r"[0-9a-fA-F]{32}", h):
        hits.append(("md5?", "32 hex chars — possibly MD5"))
    if re.fullmatch(r"[0-9a-fA-F]{40}", h):
        hits.append(("sha1?", "40 hex chars — possibly SHA-1"))
    if re.fullmatch(r"[0-9a-fA-F]{64}", h):
        hits.append(("sha256?", "64 hex chars — possibly SHA-256"))
    if re.fullmatch(r"[0-9a-fA-F]{128}", h):
        hits.append(("sha512?", "128 hex chars — possibly SHA-512"))
    return hits


def action_identify() -> None:
    """Interactive hash-format identifier (NEW v1.1)."""
    show_banner()
    print(color("  ┌─ IDENTIFY PASSWORD HASH", C.YELLOW + C.BOLD))
    print()
    _info("Heuristic detection of bcrypt / Argon2 / crypt / hex digests.")
    print()
    raw = _ask("Hash string", "")
    if not raw:
        _err("Empty input."); pause(); return
    hits = identify_passhash(raw)
    print()
    if not hits:
        _warn("No known format matched.")
    else:
        for name, note in hits:
            _ok(f"{name:<18}  {color(note, C.DIM)}")
    pause()

# ═══════════════════════════════════════════════════════════════
