from __future__ import annotations

from pathlib import Path
import json

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _section, color, pause
from .input_helpers import _ask
from .key_io import import_key

# ═══════════════════════════════════════════════════════════════
# ACTION 8 — IMPORT & INSPECT
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_import() -> None:
    show_banner()
    print(color("  ┌─ IMPORT & INSPECT KEY BUNDLE", C.YELLOW + C.BOLD))
    print()
    _info("Load and inspect a previously saved OKey JSON bundle.")
    print()

    path_str = _ask("Path to JSON file", "")
    if not path_str:
        _err("No path provided."); pause(); return

    path = Path(path_str.strip())
    if not path.exists():
        _err(f"File not found: {path}"); pause(); return

    try:
        bundle = import_key(path)
    except (ValueError, json.JSONDecodeError, OSError) as e:
        _err(f"Import error: {e}"); pause(); return

    print()
    print(SEP2)
    _section("BUNDLE CONTENTS")

    _hit("Tool",      bundle.get("tool", "?"))
    _hit("Version",   bundle.get("version", "?"))
    _hit("Timestamp", bundle.get("ts", "?"))

    params = bundle.get("params", {})
    if params:
        print()
        print(color("  Parameters:", C.DIM))
        for k, v in params.items():
            _hit(f"  {k.replace('_',' ').title()}", v, C.YELLOW)

    salt_hex = bundle.get("salt_hex", "")
    if salt_hex:
        _hit("Salt (hex)",
             salt_hex[:52] + ("…" if len(salt_hex) > 52 else ""),
             C.YELLOW)

    dk_hex = bundle.get("dk_hex", "")
    if dk_hex:
        _hit("DK (hex)",
             dk_hex[:52] + ("…" if len(dk_hex) > 52 else ""),
             C.MAGENTA)

    hash_str = bundle.get("hash_str", "")
    if hash_str:
        _section("HASH STRING")
        for i in range(0, len(hash_str), 72):
            print(f"    {color(hash_str[i:i+72], C.GREEN)}")

    print()
    print(SEP2)
    pause()
