from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _ok, _section, _tip, _warn, color, pause
from .input_helpers import _ask_pass
from .strength_engine import _check_rules, _crack_time, _entropy_bits, _score_rules, _strength_bar, _strength_label

# ═══════════════════════════════════════════════════════════════
# ACTION 2 — PASSWORD STRENGTH
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_strength() -> None:
    show_banner()
    print(color("  ┌─ PASSWORD STRENGTH ANALYSER", C.YELLOW + C.BOLD))
    print()

    password = _ask_pass("Password to analyse")
    if not password:
        _err("Empty input."); pause(); return

    entropy    = _entropy_bits(password)
    label, col = _strength_label(entropy)
    rules      = _check_rules(password)
    crack      = _crack_time(entropy)
    score      = _score_rules(rules)

    print()
    print(SEP2)
    _section("STRENGTH ANALYSIS")

    _hit("Length",         len(password))
    _hit("Entropy",        _strength_bar(entropy), "")
    _hit("Strength",       color(label, col + C.BOLD), "")
    _hit("Offline crack",  crack,
         C.GREEN  if entropy >= 80
         else C.YELLOW if entropy >= 50
         else C.RED)
    _hit("Policy score",
         color(f"{score} / 80", C.WHITE), "")
    print()

    # ── Rules checklist ───────────────────────────────────────
    _section("RULES")
    for rule, passed in rules.items():
        icon  = color("✔", C.GREEN) if passed else color("✘", C.RED)
        label2 = (color(rule, C.WHITE)
                  if passed
                  else color(rule, C.DIM))
        print(f"  {icon}  {label2}")

    # ── Character composition ─────────────────────────────────
    _section("COMPOSITION")
    lower  = sum(1 for c in password if c.islower())
    upper  = sum(1 for c in password if c.isupper())
    digits = sum(1 for c in password if c.isdigit())
    spec   = len(password) - lower - upper - digits
    total  = len(password)

    for lbl, cnt, col2 in (
        ("Lowercase",  lower,  C.CYAN),
        ("Uppercase",  upper,  C.YELLOW),
        ("Digits",     digits, C.GREEN),
        ("Special",    spec,   C.MAGENTA),
    ):
        bar_n = int(cnt / max(total, 1) * 24)
        bar   = (color("█" * bar_n, col2)
                 + color("░" * (24 - bar_n), C.DIM))
        pct   = int(cnt / max(total, 1) * 100)
        print(
            f"  {color(lbl, C.WHITE):<14}"
            f"  {color(str(cnt), col2):<4}"
            f"  [{bar}]  {color(str(pct)+'%', C.DIM)}"
        )

    # ── Unique character ratio ────────────────────────────────
    unique_ratio = len(set(password)) / max(len(password), 1)
    _tip(f"Unique characters: {len(set(password))}  "
         f"({unique_ratio*100:.0f}% unique)")

    # ── Suggestions ───────────────────────────────────────────
    _section("SUGGESTIONS")
    suggestions = 0
    if entropy < 50:
        _warn("Use a longer password (≥ 16 chars is ideal)."); suggestions += 1
    if not rules["uppercase"]:
        _warn("Add uppercase letters (A–Z)."); suggestions += 1
    if not rules["digit"]:
        _warn("Add digits (0–9)."); suggestions += 1
    if not rules["special char"]:
        _warn("Add special characters (!@#$…)."); suggestions += 1
    if not rules["no sequences"]:
        _warn("Avoid sequential patterns (abc, 1234)."); suggestions += 1
    if not rules["no repeats (3+)"]:
        _warn("Avoid repeated characters (aaa, 111)."); suggestions += 1
    if not rules["not common"]:
        _warn("This is a very common password — change it immediately!"); suggestions += 1
    if unique_ratio < 0.5:
        _warn("Too many repeated characters. Increase variety."); suggestions += 1
    if suggestions == 0:
        _ok("Excellent password — no suggestions.")

    _tip("Use option [7] to generate a strong password.")

    print()
    print(SEP2)
    pause()
