from __future__ import annotations

import sys
import time

from .action_benchmark import action_benchmark
from .action_derive import action_derive
from .action_genpass import action_genpass
from .action_hmac import action_hmac
from .action_import import action_import
from .action_salt import action_salt
from .action_strength import action_strength
from .action_verify import action_verify
from .banner import show_banner
from .colour_design_system import C, SEP, _warn, clear, color
from .config import DEV, SITE
from .help_screen import action_identify, show_help
from .logging_setup import log
from .optional_deps import HAVE_ARGON2, HAVE_BCRYPT, HAVE_CLIP

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


_MENU_ITEMS = [
    ("1", "Derive Key",           "password → cryptographic key"),
    ("2", "Password Strength",    "entropy + rules + crack time"),
    ("3", "Verify Hash",          "timing-safe password verification"),
    ("4", "Benchmark KDFs",       "measure speed on this machine"),
    ("5", "Salt Generator",       "CSPRNG salts / keys / IVs"),
    ("6", "HMAC Sign / Verify",   "message authentication tags"),
    ("7", "Password Generator",   "secure random passwords"),
    ("8", "Import & Inspect",     "load saved key bundles"),
    ("9", "Identify Hash",        "detect bcrypt/Argon2/crypt/hex"),
]

_ACTIONS = {
    "1": action_derive,
    "2": action_strength,
    "3": action_verify,
    "4": action_benchmark,
    "5": action_salt,
    "6": action_hmac,
    "7": action_genpass,
    "8": action_import,
    "9": action_identify,
    "H": show_help,
}

def main_menu() -> None:
    while True:
        show_banner()

        # Dependency status bar
        deps = [
            (HAVE_BCRYPT,  "bcrypt"),
            (HAVE_ARGON2,  "argon2"),
            (HAVE_CLIP,    "pyperclip"),
        ]
        dep_line = "  "
        for avail, name in deps:
            if avail:
                dep_line += color(f"✔ {name}  ", C.GREEN)
            else:
                dep_line += color(f"○ {name}  ", C.DIM)
        print(dep_line)
        print()

        # Menu items
        for k, name, desc in _MENU_ITEMS:
            k_c   = color(f"[{k}]", C.MAGENTA)
            n_c   = color(name,     C.WHITE)
            d_c   = color(f"─ {desc}", C.DIM)
            print(f"  {k_c}  {n_c:<26} {d_c}")

        print()
        k_h = color("[H]", C.YELLOW)
        k_x = color("[X]", C.RED)
        print(f"  {k_h}  {color('Help', C.YELLOW)}"
              f"                             "
              f"{k_x}  {color('Exit', C.RED)}")
        print()
        print(SEP)

        try:
            choice = input(
                color("  [»] Select: ", C.CYAN)
            ).strip().upper()
        except EOFError:
            print(color(f"\n\n  [✔] OKey closed.  {DEV}  ·  {SITE}\n", C.CYAN))
            sys.exit(0)

        if choice in _ACTIONS:
            _ACTIONS[choice]()
        elif choice in ("X", "Q", "0", "EXIT", "QUIT"):
            clear()
            print(color(
                f"\n  [✔] OKey closed.  {DEV}  ·  {SITE}\n",
                C.CYAN))
            log.info("OKey session ended.")
            sys.exit(0)
        else:
            _warn("Invalid choice — use 1–9, H, or X.")
            time.sleep(0.5)


# ═══════════════════════════════════════════════════════════════
