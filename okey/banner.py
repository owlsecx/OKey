from __future__ import annotations

from .colour_design_system import C, SEP, clear, color
from .config import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def show_banner() -> None:
    clear()
    print(color("""
  ██████╗ ██╗  ██╗███████╗██╗   ██╗
 ██╔═══██╗██║ ██╔╝██╔════╝╚██╗ ██╔╝
 ██║   ██║█████╔╝ █████╗   ╚████╔╝
 ██║   ██║██╔═██╗ ██╔══╝    ╚██╔╝
 ╚██████╔╝██║  ██╗███████╗   ██║
  ╚═════╝ ╚═╝  ╚═╝╚══════╝   ╚═╝""", C.MAGENTA))

    tag_line = (
        color("  OKey", C.MAGENTA + C.BOLD)
        + color("  —  Key Derivation & Password Hashing  ", C.WHITE)
        + color(VERSION, C.DIM)
    )
    print(tag_line)
    print(
        color("  " + DEV, C.CYAN)
        + color("  ·  " + SITE, C.CYAN)
    )
    print(SEP)
