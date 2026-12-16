from __future__ import annotations

from datetime import datetime

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _info, _ok, _section, _warn, color, pause
from .config import OUTPUT_DIR, TOOL, VERSION
from .input_helpers import _ask, _ask_int, _copy_to_clipboard
from .key_io import export_key
from .password_generator import generate_password
from .strength_engine import _entropy_bits, _strength_label

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — PASSWORD GENERATOR
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_genpass() -> None:
    show_banner()
    print(color("  ┌─ SECURE PASSWORD GENERATOR", C.YELLOW + C.BOLD))
    print()
    _info("Generate cryptographically secure passwords.")
    _info("Guarantees at least one character from each enabled class.")
    print()

    length     = _ask_int("Password length", 20, 8, 256)
    use_lower  = _ask("Include lowercase (a-z)? (y/n)", "y").lower() == "y"
    use_upper  = _ask("Include uppercase (A-Z)? (y/n)", "y").lower() == "y"
    use_digits = _ask("Include digits (0-9)?    (y/n)", "y").lower() == "y"
    use_special= _ask("Include special chars?   (y/n)", "y").lower() == "y"
    excl_ambig = _ask("Exclude ambiguous (0/O/1/l)? (y/n)", "n").lower() == "y"
    count      = _ask_int("How many passwords to generate?", 5, 1, 50)

    print()
    print(SEP2)
    _section(f"GENERATED PASSWORDS  ({count})")

    passwords = []
    for i in range(count):
        try:
            pw  = generate_password(
                length, use_lower, use_upper,
                use_digits, use_special, excl_ambig)
            ent = _entropy_bits(pw)
            lbl, col = _strength_label(ent)
            print(
                f"  {color(str(i+1).zfill(2), C.DIM)}  "
                f"{color(pw, C.GREEN + C.BOLD)}"
                f"  {color(f'{ent:.0f}b', C.DIM)}"
                f"  {color(lbl, col)}"
            )
            passwords.append(pw)
        except ValueError as e:
            _err(str(e)); break

    print()
    print(SEP2)

    if passwords:
        if _ask("Copy first password to clipboard? (y/n)", "n").lower() == "y":
            if _copy_to_clipboard(passwords[0]):
                _ok(f"Copied: {color(passwords[0], C.GREEN)}")
            else:
                _warn("Clipboard not available.")

        if _ask("Save all to file? (y/n)", "n").lower() == "y":
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out   = OUTPUT_DIR / f"okey_passwords_{stamp}.json"
            try:
                export_key(out, {
                    "tool":      TOOL,
                    "version":   VERSION,
                    "ts":        datetime.now().isoformat(),
                    "count":     count,
                    "length":    length,
                    "passwords": passwords,
                })
                _ok(f"Saved → {out}")
                _warn("Handle password files with care — "
                      "delete when no longer needed.")
            except OSError as e:
                _err(f"Save failed: {e}")

    pause()
