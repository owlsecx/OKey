from __future__ import annotations

from datetime import datetime
import base64
import time

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _section, _tip, _warn, color, pause
from .config import OUTPUT_DIR, TOOL, VERSION
from .input_helpers import _ask, _ask_int, _ask_pass, _copy_to_clipboard
from .kdf import kdf_argon2_hash, kdf_bcrypt_hash, kdf_hkdf, kdf_pbkdf2, kdf_scrypt
from .kdf_menu import KDF_INFO, _show_kdf_menu
from .key_io import export_key
from .logging_setup import log
from .salt_generator import gen_salt
from .strength_engine import _entropy_bits

# ═══════════════════════════════════════════════════════════════
# ACTION 1 — DERIVE KEY
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def action_derive() -> None:
    show_banner()
    print(color("  ┌─ DERIVE CRYPTOGRAPHIC KEY", C.YELLOW + C.BOLD))
    print()
    _info("Derive a fixed-length key from a password.")
    _info("Use the derived key for AES / ChaCha20 / HMAC.")
    print()

    _show_kdf_menu()
    kdf_ch = _ask("KDF", "1")
    if kdf_ch not in KDF_INFO:
        _err("Invalid KDF choice."); pause(); return

    name, _, avail = KDF_INFO[kdf_ch]
    if not avail:
        _err(f"{name} is not installed.  "
             f"Run: pip install "
             f"{'bcrypt' if kdf_ch=='4' else 'argon2-cffi'}")
        pause(); return

    password = _ask_pass("Password")
    if not password:
        _err("Password cannot be empty."); pause(); return

    # Quick entropy warning
    ent = _entropy_bits(password)
    if ent < 36:
        _warn(f"Password entropy is low ({ent:.1f} bits). "
              "Consider using option 7 — Password Generator.")
        if _ask("Continue anyway? (y/n)", "y").lower() != "y":
            pause(); return

    # Salt
    print()
    print(f"  {color('[1]', C.GREEN)} Generate random salt  "
          f"{color('(recommended)', C.DIM)}")
    print(f"  {color('[2]', C.GREEN)} Enter existing hex salt")
    sc = _ask("Salt option", "1")

    if sc == "2":
        raw = _ask("Hex salt", "")
        try:
            salt = bytes.fromhex(
                raw.strip().replace(" ", ""))
            if len(salt) < 8:
                _warn("Salt is very short (< 8 bytes).")
        except ValueError as e:
            _err(f"Invalid hex: {e}"); pause(); return
    else:
        n    = _ask_int("Salt length (bytes)", 32, 8, 4096)
        salt = gen_salt(n)
        _ok(f"Salt ({n}B): {color(salt.hex(), C.YELLOW)}")

    # Per-KDF parameters
    print()
    dk     = b""
    meta   = {}
    elapsed = 0.0

    try:
        if kdf_ch == "1":
            iters  = _ask_int("Iterations", 600_000, 10_000, 10_000_000)
            dk_len = _ask_int("Output length (bytes)", 32, 16, 512)
            t0 = time.perf_counter()
            dk = kdf_pbkdf2(password, salt, iters, dk_len, "sha256")
            elapsed = time.perf_counter() - t0
            meta = {"algorithm": "PBKDF2-SHA256",
                    "iterations": iters, "dk_len": dk_len}

        elif kdf_ch == "2":
            iters  = _ask_int("Iterations", 600_000, 10_000, 10_000_000)
            dk_len = _ask_int("Output length (bytes)", 64, 16, 512)
            t0 = time.perf_counter()
            dk = kdf_pbkdf2(password, salt, iters, dk_len, "sha512")
            elapsed = time.perf_counter() - t0
            meta = {"algorithm": "PBKDF2-SHA512",
                    "iterations": iters, "dk_len": dk_len}

        elif kdf_ch == "3":
            n_exp  = _ask_int("N exponent (2^N)", 14, 10, 20)
            r      = _ask_int("r (block size)",   8,  1, 64)
            p      = _ask_int("p (parallelism)",  1,  1, 64)
            dk_len = _ask_int("Output bytes",    32, 16, 512)
            t0 = time.perf_counter()
            dk = kdf_scrypt(password, salt, 2**n_exp, r, p, dk_len)
            elapsed = time.perf_counter() - t0
            meta = {"algorithm": "scrypt",
                    "N": 2**n_exp, "r": r, "p": p, "dk_len": dk_len}

        elif kdf_ch == "4":
            rounds = _ask_int("Cost rounds (4–31)", 12, 4, 31)
            t0 = time.perf_counter()
            dk = kdf_bcrypt_hash(password, rounds)
            elapsed = time.perf_counter() - t0
            meta = {"algorithm": "bcrypt", "rounds": rounds}

        elif kdf_ch == "5":
            tc   = _ask_int("Time cost",   3, 1, 16)
            mc   = _ask_int("Memory (KB)", 65536, 8192, 1048576)
            para = _ask_int("Parallelism", 4, 1, 16)
            t0 = time.perf_counter()
            dk_str  = kdf_argon2_hash(password, tc, mc, para)
            elapsed = time.perf_counter() - t0
            dk      = dk_str.encode("utf-8")
            meta    = {"algorithm": "Argon2id",
                       "time_cost": tc,
                       "memory_kb": mc,
                       "parallelism": para}

        elif kdf_ch == "6":
            _tip("HKDF derives keys from high-entropy IKM (not weak passwords).")
            info_s = _ask("Info/context string (optional)", "okey-hkdf")
            dk_len = _ask_int("Output length (bytes)", 32, 16, 255)
            t0 = time.perf_counter()
            dk = kdf_hkdf(password.encode("utf-8"), salt,
                          info_s.encode("utf-8"), dk_len, "sha256")
            elapsed = time.perf_counter() - t0
            meta = {"algorithm": "HKDF-SHA256",
                    "info": info_s, "dk_len": dk_len}

    except ImportError as e:
        _err(str(e)); pause(); return
    except (ValueError, OSError) as e:
        _err(f"KDF error: {e}")
        log.error("KDF error: %s", e)
        pause(); return
    except Exception as e:
        _err(f"Unexpected error: {e}")
        log.exception("Unexpected error in action_derive")
        pause(); return

    # ── Display result ────────────────────────────────────────
    print()
    print(SEP2)
    _section("DERIVED KEY")

    for k, v in meta.items():
        _hit(k.replace("_", " ").title(), v)
    salt_hex = salt.hex()
    _hit("Salt (hex)",
         (salt_hex[:52] + "…") if len(salt_hex) > 52
         else salt_hex,
         C.YELLOW)
    _hit("Time", f"{elapsed:.3f} s",
         C.GREEN if elapsed >= 0.3 else C.YELLOW)
    if elapsed < 0.1:
        _warn("Hash computed in < 0.1 s — parameters may be too weak.")

    print()
    is_raw = isinstance(dk, bytes) and kdf_ch not in ("4", "5")
    if is_raw:
        _hit("Hex",
             color(dk.hex(), C.MAGENTA), "")
        _hit("Base64",
             color(base64.b64encode(dk).decode(), C.CYAN), "")
        _hit("Base64url",
             color(base64.urlsafe_b64encode(dk).decode(),
                   C.BLUE), "")
    else:
        # bcrypt / argon2 — structured hash string
        hash_str = dk.decode("utf-8", errors="replace")
        _section("FULL HASH STRING")
        for i in range(0, len(hash_str), 72):
            print(f"    {color(hash_str[i:i+72], C.GREEN)}")

    print()
    print(SEP2)

    # ── Clipboard ────────────────────────────────────────────
    if is_raw:
        if _ask("Copy hex key to clipboard? (y/n)", "n"
                ).lower() == "y":
            if _copy_to_clipboard(dk.hex()):
                _ok("Copied to clipboard.")
            else:
                _warn("Clipboard not available. "
                      "Install pyperclip: pip install pyperclip")

    # ── Save ─────────────────────────────────────────────────
    if _ask("Save to file? (y/n)", "y").lower() == "y":
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out   = OUTPUT_DIR / f"okey_derived_{stamp}.json"
        bundle = {
            "tool":      TOOL,
            "version":   VERSION,
            "ts":        datetime.now().isoformat(),
            "params":    meta,
            "salt_hex":  salt.hex(),
            "dk_hex":    dk.hex()    if is_raw else "",
            "dk_b64":    base64.b64encode(dk).decode()
                         if is_raw else "",
            "hash_str":  dk.decode("utf-8", errors="replace")
                         if not is_raw else "",
        }
        try:
            export_key(out, bundle)
            _ok(f"Saved → {out}")
            log.info("Derived key saved: %s  algo=%s",
                     out, meta.get("algorithm"))
        except OSError as e:
            _err(f"Save failed: {e}")

    pause()
