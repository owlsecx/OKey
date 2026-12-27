from __future__ import annotations

import sys

from .cli_support import _parse_cli
from .colour_design_system import C, clear, color
from .config import DEV, SITE
from .logging_setup import log
from .main_menu import main_menu

# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════


def main():
    try:
        if len(sys.argv) > 1:
            _parse_cli()
        else:
            log.info("OKey session started.")
            main_menu()
    except EOFError:
        print(color(f"\n\n  [✔] OKey closed.  {DEV}  ·  {SITE}\n", C.CYAN))
        sys.exit(0)
    except KeyboardInterrupt:
        clear()
        print(color(
            f"\n  [!] OKey interrupted.  {DEV}  ·  {SITE}\n",
            C.YELLOW))
        log.info("OKey session interrupted by user.")
        sys.exit(0)
