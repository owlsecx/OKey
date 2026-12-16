from __future__ import annotations

import getpass
import subprocess

from .colour_design_system import C, color
from .optional_deps import HAVE_CLIP, pyperclip

# ═══════════════════════════════════════════════════════════════
# INPUT HELPERS
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    raw = input(
        color(f"  [»] {prompt}", C.CYAN) + suffix
        + color(": ", C.CYAN)
    ).strip()
    return raw if raw else default

def _ask_int(prompt: str, default: int,
             lo: int = 1, hi: int = 10_000_000) -> int:
    try:
        v = int(_ask(prompt, str(default)))
        return max(lo, min(v, hi))
    except ValueError:
        return default

def _ask_pass(prompt: str = "Password") -> str:
    """Read password — masked on real terminals."""
    try:
        import getpass
        pw = getpass.getpass(
            color(f"  [»] {prompt}: ", C.CYAN))
    except Exception:
        pw = input(
            color(f"  [»] {prompt}: ", C.CYAN)).strip()
    return pw

def _copy_to_clipboard(text: str) -> bool:
    """Try to copy text to system clipboard."""
    if HAVE_CLIP:
        try:
            pyperclip.copy(text)
            return True
        except Exception:
            pass
    # xclip / xsel fallback (Linux)
    for cmd in (
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
        ["wl-copy"],
    ):
        try:
            import subprocess
            subprocess.run(
                cmd, input=text.encode(),
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
        except Exception:
            continue
    return False
