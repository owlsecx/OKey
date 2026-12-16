from __future__ import annotations

from datetime import datetime
import base64
import hashlib

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _warn, color, pause
from .config import OUTPUT_DIR, TOOL, VERSION
from .input_helpers import _ask, _ask_int, _copy_to_clipboard
from .key_io import export_key
from .salt_generator import gen_salt

# ═══════════════════════════════════════════════════════════════
# ACTION 5 — SALT GENERATOR
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_salt() -> None:
    show_banner()
    print(color("  ┌─ SALT & KEY GENERATOR", C.YELLOW + C.BOLD))
    print()
    _info("Generate cryptographically secure random salts,")
    _info("keys, tokens, and IVs using the OS CSPRNG.")
    print()

    n   = _ask_int("Bytes to generate", 32, 1, 4096)
    raw = gen_salt(n)

    hex_s  = raw.hex()
    b64_s  = base64.b64encode(raw).decode()
    b64u_s = base64.urlsafe_b64encode(raw).decode()

    print()
    print(SEP2)
    _section("GENERATED VALUES")

    _hit("Length", f"{n} bytes  ({n * 8} bits)")
    print()

    def _multiline(label: str, data: str, col: str) -> None:
        print(color(f"  {label}:", C.DIM))
        for i in range(0, len(data), 68):
            print(f"    {color(data[i:i+68], col)}")
        print()

    _multiline("Hex",       hex_s,  C.YELLOW)
    _multiline("Base64",    b64_s,  C.CYAN)
    _multiline("Base64url", b64u_s, C.MAGENTA)

    sha_fp = hashlib.sha256(raw).hexdigest()
    _hit("SHA-256 fingerprint",
         sha_fp[:32] + "…", C.DIM)

    print()
    print(SEP2)

    # Clipboard
    if _ask("Copy hex to clipboard? (y/n)", "n").lower() == "y":
        if _copy_to_clipboard(hex_s):
            _ok("Copied to clipboard.")
        else:
            _warn("Clipboard not available.")

    # Save
    if _ask("Save to file? (y/n)", "n").lower() == "y":
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out   = OUTPUT_DIR / f"okey_salt_{stamp}.json"
        try:
            export_key(out, {
                "tool":      TOOL,
                "version":   VERSION,
                "ts":        datetime.now().isoformat(),
                "bytes":     n,
                "hex":       hex_s,
                "base64":    b64_s,
                "base64url": b64u_s,
                "sha256_fp": sha_fp,
            })
            _ok(f"Saved → {out}")
        except OSError as e:
            _err(f"Save failed: {e}")

    pause()
