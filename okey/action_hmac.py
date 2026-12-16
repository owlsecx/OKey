from __future__ import annotations

import base64
import time

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _warn, color, pause
from .hmac_signing import hmac_sign, hmac_verify
from .input_helpers import _ask, _copy_to_clipboard

# ═══════════════════════════════════════════════════════════════
# ACTION 6 — HMAC SIGNER
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_hmac() -> None:
    show_banner()
    print(color("  ┌─ HMAC SIGN & VERIFY", C.YELLOW + C.BOLD))
    print()
    _info("Compute or verify HMAC-SHA2 message authentication tags.")
    _info("Uses constant-time comparison to prevent timing attacks.")
    print()

    algos = {"1": "sha256", "2": "sha512", "3": "sha384"}
    for k, v in algos.items():
        print(f"  {color(k, C.MAGENTA)}  {color(v.upper(), C.WHITE)}")
    print()
    algo_ch = _ask("Hash algorithm", "1")
    algo    = algos.get(algo_ch, "sha256")

    mode = _ask("Mode — [S]ign or [V]erify", "s").upper()

    key_hex = _ask("Key (hex)", "")
    try:
        key = bytes.fromhex(key_hex.strip().replace(" ", ""))
        if len(key) < 16:
            _warn("Key is short (< 16 bytes). "
                  "Consider using a 32-byte key.")
    except ValueError:
        _err("Invalid hex key."); pause(); return

    msg_raw = _ask("Message (UTF-8 text or hex with 0x prefix)", "")
    if msg_raw.startswith("0x") or msg_raw.startswith("0X"):
        try:
            message = bytes.fromhex(msg_raw[2:])
        except ValueError:
            _err("Invalid hex message."); pause(); return
    else:
        message = msg_raw.encode("utf-8")

    if mode == "V":
        tag_hex = _ask("Expected tag (hex)", "")
        try:
            tag = bytes.fromhex(tag_hex.strip().replace(" ", ""))
        except ValueError:
            _err("Invalid hex tag."); pause(); return
        t0     = time.perf_counter()
        result = hmac_verify(key, message, tag, algo)
        elapsed = time.perf_counter() - t0
        print()
        print(SEP2)
        if result:
            _ok(color("TAG VALID  ✔  Message is authentic.",
                      C.GREEN + C.BOLD))
        else:
            _err(color("TAG INVALID  ✘  Message tampered or wrong key.",
                       C.RED + C.BOLD))
        _hit("Time", f"{elapsed:.6f} s", C.DIM)
    else:
        t0      = time.perf_counter()
        tag     = hmac_sign(key, message, algo)
        elapsed = time.perf_counter() - t0
        print()
        print(SEP2)
        _section("HMAC TAG")
        _hit("Algorithm", algo.upper())
        _hit("Tag (hex)",
             color(tag.hex(), C.MAGENTA), "")
        _hit("Tag (b64)",
             color(base64.b64encode(tag).decode(), C.CYAN), "")
        _hit("Time", f"{elapsed:.6f} s", C.DIM)
        if _ask("Copy tag (hex) to clipboard? (y/n)", "n").lower() == "y":
            if _copy_to_clipboard(tag.hex()):
                _ok("Copied.")
            else:
                _warn("Clipboard not available.")

    print(SEP2)
    pause()
