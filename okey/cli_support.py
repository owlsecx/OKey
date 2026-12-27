from __future__ import annotations

import argparse
import base64
import json
import os
import sys

from .config import DEV, SITE, VERSION
from .help_screen import identify_passhash
from .kdf import kdf_argon2_hash, kdf_bcrypt_hash, kdf_hkdf, kdf_pbkdf2, kdf_scrypt
from .main_menu import main_menu
from .password_generator import generate_password
from .salt_generator import gen_salt

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT SUPPORT
# ═══════════════════════════════════════════════════════════════


def _parse_cli() -> None:
    """CLI interface for scripting / pipeline use."""
    import argparse

    parser = argparse.ArgumentParser(
        prog="OKey",
        description="OKey — Key Derivation & Password Hashing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            f"  {DEV}  ·  {SITE}  ·  {VERSION}\n"
            "  Prefer --password-env over --password (avoids argv leakage)."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"OKey v{VERSION} — {SITE}")
    sub = parser.add_subparsers(dest="cmd")

    p_derive = sub.add_parser(
        "derive", help="Derive a key from a password (non-interactive)")
    p_derive.add_argument(
        "--password", default=None,
        help="INSECURE: visible in process list — prefer --password-env")
    p_derive.add_argument(
        "--password-env", metavar="VAR",
        help="Read password from environment variable name")
    p_derive.add_argument("--salt", default=None, help="Hex salt (omit to generate)")
    p_derive.add_argument(
        "--algo", default="pbkdf2-sha256",
        choices=["pbkdf2-sha256", "pbkdf2-sha512",
                 "scrypt", "bcrypt", "argon2id", "hkdf-sha256"])
    p_derive.add_argument("--iter", type=int, default=600_000)
    p_derive.add_argument("--len", type=int, default=32)
    p_derive.add_argument("--info", default="okey-hkdf",
                          help="HKDF info/context string")
    p_derive.add_argument("--json", action="store_true", help="Output as JSON")

    p_gen = sub.add_parser("genpass", help="Generate a secure password")
    p_gen.add_argument("--length", type=int, default=20)
    p_gen.add_argument("--count", type=int, default=1)
    p_gen.add_argument("--no-special", action="store_true")

    p_salt = sub.add_parser("salt", help="Generate a random salt / key")
    p_salt.add_argument("--bytes", type=int, default=32)
    p_salt.add_argument("--fmt", default="hex",
                        choices=["hex", "base64", "base64url"])

    p_id = sub.add_parser("identify", help="Identify a password-hash format")
    p_id.add_argument("hash", help="Hash string to identify")

    p_aud = sub.add_parser("audit", help="Wordlist audit against a PBKDF2/scrypt derived key")
    p_aud.add_argument("--wordlist", required=True, help="Candidate password list (one per line)")
    p_aud.add_argument("--salt", required=True, help="Hex salt used to derive the key")
    p_aud.add_argument("--expected", required=True, help="Expected derived key (hex)")
    p_aud.add_argument("--algo", default="pbkdf2-sha256",
                       help="pbkdf2-sha256 | pbkdf2-sha512 | scrypt (default pbkdf2-sha256)")
    p_aud.add_argument("--iter", type=int, default=600_000, help="PBKDF2 iterations")

    args = parser.parse_args()

    if args.cmd == "derive":
        if args.password_env:
            pw = os.environ.get(args.password_env)
            if pw is None:
                sys.exit(f"[✘] Env var not set: {args.password_env}")
        elif args.password is not None:
            print("[!] Warning: --password exposes secrets in process lists. "
                  "Use --password-env instead.", file=sys.stderr)
            pw = args.password
        else:
            sys.exit("[✘] Provide --password-env VAR (preferred) or --password")

        salt = (bytes.fromhex(args.salt) if args.salt else gen_salt(32))
        algo = args.algo.lower().replace("_", "-")
        if algo == "pbkdf2-sha256":
            dk = kdf_pbkdf2(pw, salt, args.iter, args.len, "sha256")
        elif algo == "pbkdf2-sha512":
            dk = kdf_pbkdf2(pw, salt, args.iter, args.len, "sha512")
        elif algo == "scrypt":
            dk = kdf_scrypt(pw, salt, 2**14, 8, 1, args.len)
        elif algo == "bcrypt":
            dk = kdf_bcrypt_hash(pw)
        elif algo == "argon2id":
            dk = kdf_argon2_hash(pw).encode()
        elif algo == "hkdf-sha256":
            dk = kdf_hkdf(pw.encode("utf-8"), salt,
                          args.info.encode("utf-8"), args.len, "sha256")
        else:
            sys.exit("Unknown algorithm.")

        if args.json:
            print(json.dumps({
                "algorithm": args.algo,
                "salt_hex": salt.hex(),
                "dk_hex": dk.hex() if isinstance(dk, bytes) else "",
                "dk_b64": (base64.b64encode(dk).decode()
                           if isinstance(dk, bytes) else ""),
            }))
        else:
            print(dk.hex() if isinstance(dk, bytes) else dk.decode())

    elif args.cmd == "genpass":
        for _ in range(args.count):
            print(generate_password(
                length=args.length, use_special=not args.no_special))

    elif args.cmd == "salt":
        raw = gen_salt(args.bytes)
        if args.fmt == "hex":
            print(raw.hex())
        elif args.fmt == "base64":
            print(base64.b64encode(raw).decode())
        else:
            print(base64.urlsafe_b64encode(raw).decode())

    elif args.cmd == "identify":
        hits = identify_passhash(args.hash)
        if not hits:
            print("unknown")
            sys.exit(1)
        for name, note in hits:
            print(f"{name}\t{note}")

    elif args.cmd == "audit":
        import hmac as _hm
        try:
            salt = bytes.fromhex(args.salt.strip().replace(" ", ""))
            expected = bytes.fromhex(args.expected.strip().replace(" ", ""))
        except ValueError as exc:
            sys.exit(f"[\u2718] Invalid hex: {exc}")
        algo = args.algo.lower()
        dklen = len(expected)

        def _derive(cand: str) -> bytes:
            if algo == "pbkdf2-sha256":
                return kdf_pbkdf2(cand, salt, args.iter, dklen, "sha256")
            if algo == "pbkdf2-sha512":
                return kdf_pbkdf2(cand, salt, args.iter, dklen, "sha512")
            if algo == "scrypt":
                return kdf_scrypt(cand, salt, 2**14, 8, 1, dklen)
            sys.exit(f"[\u2718] Unsupported --algo for audit: {args.algo}")

        tried = 0
        try:
            with open(args.wordlist, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    cand = line.rstrip("\r\n")
                    if not cand:
                        continue
                    tried += 1
                    if _hm.compare_digest(_derive(cand), expected):
                        print(f"[\u2714] PASSWORD FOUND after {tried} guess(es): {cand}")
                        sys.exit(0)
        except OSError as exc:
            sys.exit(f"[\u2718] {exc}")
        print(f"[!] No match in {tried} candidate(s) — password not in this list.",
              file=sys.stderr)
        sys.exit(1)

    else:
        main_menu()
