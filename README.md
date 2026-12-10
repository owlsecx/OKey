# 🦉 OKey

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0c10?style=flat-square"/>
  <img src="https://img.shields.io/badge/Category-OCipher-blue?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-Source_by_2027-red?style=flat-square"/>
  <img src="https://img.shields.io/badge/Part%20of-OwlSec%20Toolkit-7b5ea7?style=flat-square"/>
  <img src="https://img.shields.io/badge/Version-1.1-cyan?style=flat-square"/>
</p>

> **OKey** — Key Derivation & Password Hashing

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

---

## 📌 Overview

OKey derives cryptographic keys from passwords and manages password hashing utilities. It supports PBKDF2, scrypt, bcrypt, Argon2id, and HKDF (stdlib for PBKDF2/scrypt; optional libs for bcrypt/Argon2), plus password generation, salt generation, and hash-format identification via subcommands.

---

## ✨ Features

- Key derivation subcommand with PBKDF2-SHA256/512, scrypt, bcrypt, argon2id, and hkdf-sha256
- Password via `--password-env` (preferred) or `--password`; hex salt generation when omitted
- Configurable iteration count, output length, and HKDF info string; JSON output option
- Secure password generator with length/count and optional no-special charset
- Random salt/key generation in hex, base64, or base64url formats
- Password-hash format identification for common hash strings

---

## ⚙️ Requirements

- **Linux**
- **No Python installation needed** — runs as a standalone executable

---

## 🚀 Usage

```bash
./OKey derive --password-env PASS --algo pbkdf2-sha256 --iter 600000 --json
./OKey genpass --length 24 --count 3
./OKey salt --bytes 32 --fmt hex
./OKey --help
```

---

## 📦 Part of OwlSec Toolkit

This tool is part of the **OwlSec** suite — a collection of 275+ security and privacy tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Owlsec LLC. All rights reserved — source will be published by 1 January 2027.

*Tools are distributed as pre-built executables until their source is published, by 1 January 2027 at the latest.*

---

## 🔍 Verification & Transparency

This tool is a pre-built executable until its source is published. These files let you see exactly what is inside it,
without the source:

- [`SBOM.cdx.json`](SBOM.cdx.json) — CycloneDX inventory: SHA-256 of this
  binary, bundled CPython version, and every bundled library with its exact
  version and license. Feed it to Grype, Trivy or Dependency-Track to audit
  our dependencies for CVEs yourself.
- [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) — the full license text
  of every third-party component, extracted from this binary.

**No telemetry, no analytics, no licence check-in.** This tool does not phone
home. Verify that claim yourself:

```bash
sudo strace -f -e trace=network ./OKey --help   # watch every network call
firejail --net=none ./OKey --help               # deny the network entirely
```

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)
