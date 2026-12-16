from __future__ import annotations

import os
import sys

# ═══════════════════════════════════════════════════════════════
# TERMINAL COLOUR SYSTEM
# ═══════════════════════════════════════════════════════════════


def _supports_color() -> bool:
    """Detect if the terminal supports ANSI colours."""
    if os.environ.get("NO_COLOR"):
        return False
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32  # type: ignore
            kernel32.SetConsoleMode(
                kernel32.GetStdHandle(-11), 7)
            return True
        except Exception:
            return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

_COLOR_ON = _supports_color()

class C:
    RED     = "\033[91m"   if _COLOR_ON else ""
    GREEN   = "\033[92m"   if _COLOR_ON else ""
    YELLOW  = "\033[93m"   if _COLOR_ON else ""
    CYAN    = "\033[96m"   if _COLOR_ON else ""
    WHITE   = "\033[97m"   if _COLOR_ON else ""
    BOLD    = "\033[1m"    if _COLOR_ON else ""
    RESET   = "\033[0m"    if _COLOR_ON else ""
    MAGENTA = "\033[95m"   if _COLOR_ON else ""
    BLUE    = "\033[94m"   if _COLOR_ON else ""
    DIM     = "\033[2m"    if _COLOR_ON else ""
    ORANGE  = "\033[38;5;208m" if _COLOR_ON else ""
    ITALIC  = "\033[3m"    if _COLOR_ON else ""

def color(text: object, clr: str) -> str:
    return clr + str(text) + C.RESET

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")

def pause() -> None:
    input(color(
        "\n  [↩] Press Enter to return to menu…",
        C.YELLOW))

SEP  = color("─" * 64, C.CYAN)
SEP2 = color("═" * 64, C.MAGENTA)
SEP3 = color("·" * 64, C.DIM)

def _ok(msg: str)   -> None:
    print(f"  {color('[✔]', C.GREEN)}  {msg}")
def _warn(msg: str) -> None:
    print(f"  {color('[!]', C.ORANGE)}  {msg}")
def _err(msg: str)  -> None:
    print(f"  {color('[✘]', C.RED)}  {msg}")
def _info(msg: str) -> None:
    print(f"  {color('[*]', C.CYAN)}  {msg}")
def _tip(msg: str)  -> None:
    print(f"  {color('[→]', C.BLUE)}  {color(msg, C.DIM)}")

def _hit(label: str, value: object, col: str = C.WHITE) -> None:
    lbl = color(f"  {label:<28}", C.DIM)
    val = color(str(value), col)
    print(lbl + val)

def _section(title: str) -> None:
    print()
    print(color(f"  ┌─ {title}", C.YELLOW + C.BOLD))
    print()
