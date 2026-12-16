from __future__ import annotations

import hmac as _hmac
import time

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, color, pause
from .input_helpers import _ask, _ask_int, _ask_pass
from .kdf import kdf_argon2_verify, kdf_bcrypt_verify, kdf_pbkdf2, kdf_scrypt
from .kdf_menu import KDF_INFO, _show_kdf_menu
from .logging_setup import log

# ═══════════════════════════════════════════════════════════════
# ACTION 3 — VERIFY HASH
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_verify() -> None:
    show_banner()
    print(color("  ┌─ VERIFY PASSWORD / HASH", C.YELLOW + C.BOLD))
    print()
    _info("Check if a password matches a stored hash.")
    _info("Uses constant-time comparison to prevent timing attacks.")
    print()

    _show_kdf_menu()
    kdf_ch = _ask("KDF", "1")
    if kdf_ch not in KDF_INFO:
        _err("Invalid KDF."); pause(); return

    name, _, avail = KDF_INFO[kdf_ch]
    if not avail:
        _err(f"{name} is not installed."); pause(); return

    password = _ask_pass("Password to verify")
    if not password:
        _err("Empty."); pause(); return

    print()

    salt     = b""
    expected = b""
    hash_str = ""

    if kdf_ch in ("4", "5"):
        hash_str = _ask("Stored hash", "")
        if not hash_str:
            _err("Empty hash."); pause(); return
    else:
        salt_hex = _ask("Salt (hex)", "")
        dk_hex   = _ask("Expected DK (hex)", "")
        try:
            salt     = bytes.fromhex(salt_hex.strip().replace(" ", ""))
            expected = bytes.fromhex(dk_hex.strip().replace(" ", ""))
        except ValueError as e:
            _err(f"Invalid hex: {e}"); pause(); return

    # ── Verify ────────────────────────────────────────────────
    t0    = time.perf_counter()
    valid = False
    try:
        if kdf_ch == "1":
            iters    = _ask_int("Iterations", 600_000, 10_000, 10_000_000)
            computed = kdf_pbkdf2(password, salt, iters,
                                  len(expected), "sha256")
            valid    = _hmac.compare_digest(computed, expected)

        elif kdf_ch == "2":
            iters    = _ask_int("Iterations", 600_000, 10_000, 10_000_000)
            computed = kdf_pbkdf2(password, salt, iters,
                                  len(expected), "sha512")
            valid    = _hmac.compare_digest(computed, expected)

        elif kdf_ch == "3":
            n_exp    = _ask_int("N exponent", 14, 10, 20)
            r        = _ask_int("r", 8, 1, 64)
            p        = _ask_int("p", 1, 1, 64)
            computed = kdf_scrypt(password, salt,
                                  2**n_exp, r, p, len(expected))
            valid    = _hmac.compare_digest(computed, expected)

        elif kdf_ch == "4":
            valid = kdf_bcrypt_verify(
                password, hash_str.encode("utf-8"))

        elif kdf_ch == "5":
            valid = kdf_argon2_verify(password, hash_str)

    except ImportError as e:
        _err(str(e)); pause(); return
    except Exception as e:
        _err(f"Verification error: {e}")
        log.exception("Verify error: %s", e)
        pause(); return

    elapsed = time.perf_counter() - t0

    print()
    print(SEP2)
    if valid:
        print(f"\n  {color('▓' * 34, C.GREEN)}")
        print(f"  {color('  ✔  PASSWORD MATCHES', C.GREEN + C.BOLD)}")
        print(f"  {color('  Hash verified successfully.', C.GREEN)}")
        print(f"  {color('▓' * 34, C.GREEN)}\n")
    else:
        print(f"\n  {color('▓' * 34, C.RED)}")
        print(f"  {color('  ✘  DOES NOT MATCH', C.RED + C.BOLD)}")
        print(f"  {color('  Incorrect password or wrong parameters.', C.RED)}")
        print(f"  {color('▓' * 34, C.RED)}\n")

    _hit("Result",
         color("VALID ✔", C.GREEN + C.BOLD)
         if valid
         else color("INVALID ✘", C.RED), "")
    _hit("Verification time", f"{elapsed:.4f} s", C.DIM)
    print(SEP2)
    log.info("Verify: algo=%s valid=%s time=%.4fs",
             KDF_INFO[kdf_ch][0], valid, elapsed)
    pause()
