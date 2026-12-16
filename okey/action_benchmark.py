from __future__ import annotations

import time

from .banner import show_banner
from .colour_design_system import C, SEP2, _info, _ok, _section, _tip, color, pause
from .input_helpers import _ask
from .kdf import kdf_argon2_hash, kdf_bcrypt_hash, kdf_pbkdf2, kdf_scrypt
from .optional_deps import HAVE_ARGON2, HAVE_BCRYPT
from .salt_generator import gen_salt

# ═══════════════════════════════════════════════════════════════
# ACTION 4 — KDF BENCHMARK
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_benchmark() -> None:
    show_banner()
    print(color("  ┌─ KDF BENCHMARK", C.YELLOW + C.BOLD))
    print()
    _info("Measure how long each KDF takes on this machine.")
    _info("Helps choose parameters that balance security and UX.")
    _tip("Target: 0.5 – 1.0 second per hash for interactive auth.")
    print()

    password = "BenchmarkPassword123!@#"
    salt     = gen_salt(32)
    target_s = float(_ask("Target time per hash (s)", "1.0"))

    _section("RUNNING BENCHMARKS …")

    results = []
    spinner = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    spin_i  = [0]

    def _run(label: str, fn):
        sp = color(spinner[spin_i[0] % len(spinner)], C.CYAN)
        print(f"  {sp}  {color(label, C.WHITE)} …",
              end="\r", flush=True)
        spin_i[0] += 1
        t0      = time.perf_counter()
        fn()
        elapsed = time.perf_counter() - t0
        results.append((label, elapsed))
        print(f"  {color('✔', C.GREEN)}  "
              f"{color(label, C.WHITE):<38}"
              f"  {color(f'{elapsed:.3f}s', C.YELLOW)}")
        return elapsed

    # PBKDF2-SHA256
    for iters in (100_000, 300_000, 600_000, 1_000_000):
        e = _run(
            f"PBKDF2-SHA256  i={iters:,}",
            lambda i=iters: kdf_pbkdf2(password, salt, i, 32))
        if e > target_s * 2.5:
            break

    # scrypt
    for n_exp in (12, 14, 15, 17):
        try:
            e = _run(
                f"scrypt         N=2^{n_exp}",
                lambda x=n_exp: kdf_scrypt(
                    password, salt, 2**x, 8, 1, 32))
            if e > target_s * 2.5:
                break
        except Exception:
            pass

    # bcrypt
    if HAVE_BCRYPT:
        for rnd in (10, 12, 14):
            e = _run(
                f"bcrypt         cost={rnd}",
                lambda r=rnd: kdf_bcrypt_hash(password, r))
            if e > target_s * 2.5:
                break

    # Argon2id
    if HAVE_ARGON2:
        for tc, mc in ((2, 32768), (3, 65536), (4, 131072)):
            e = _run(
                f"Argon2id       t={tc} m={mc//1024}M",
                lambda t=tc, m=mc: kdf_argon2_hash(
                    password, t, m, 4))
            if e > target_s * 2.5:
                break

    # ── Display summary ───────────────────────────────────────
    print()
    print(SEP2)
    _section("SUMMARY")
    print(
        f"  {color('KDF', C.WHITE):<42}"
        f"  {color('TIME', C.WHITE):>8}"
        f"  {color('BAR', C.WHITE)}"
    )
    print(color("  " + "─" * 60, C.DIM))

    for label, elapsed in results:
        diff  = abs(elapsed - target_s)
        col   = (C.GREEN  if diff < 0.3
                 else C.YELLOW if diff < 0.8
                 else C.DIM)
        bar_n = min(int(elapsed / target_s * 16), 32)
        bar   = (color("█" * bar_n, col)
                 + color("░" * (16 - min(bar_n, 16)), C.DIM))
        status = (
            color("✔ ON TARGET", C.GREEN)
            if target_s * 0.7 <= elapsed <= target_s * 1.5
            else color("TOO FAST",  C.YELLOW)
            if elapsed < target_s * 0.7
            else color("SLOW",      C.DIM)
        )
        print(
            f"  {color(label, C.WHITE):<42}"
            f"  {color(f'{elapsed:.3f}s', col):>8}"
            f"  [{bar}]  {status}"
        )

    # Recommendation
    _section("RECOMMENDATION")
    best = min(results, key=lambda x: abs(x[1] - target_s))
    _ok(f"Best match: {color(best[0].strip(), C.MAGENTA)}"
        f"  ({best[1]:.3f}s)")
    _info("Aim for 0.5 – 1.0 s per hash: balances security and UX.")
    _tip("Increase parameters over time as hardware improves.")

    print()
    print(SEP2)
    pause()
