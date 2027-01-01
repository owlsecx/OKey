<h1 align="center">🦉 OKey</h1>

<p align="center"><b>Key Derivation &amp; Password Hashing</b><br/>
PBKDF2 · scrypt · HKDF · bcrypt* · Argon2* · strength meter · HMAC · hash identify · benchmark</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCipher"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OKey/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY.** A key-management and password-hashing utility.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · Python standard library (bcrypt/argon2/pyperclip optional).

OKey derives cryptographic keys from passwords using PBKDF2, scrypt and HKDF
(all standard library) and, when the optional libraries are installed, bcrypt
and Argon2. It also provides a password-strength meter (entropy + rule scoring
against a common-password list), salt generation, hash verification, a KDF
benchmark, a secure password generator, HMAC signing / verification, password-
hash format identification and portable JSON key export / import. Passwords can
be supplied via `--password-env` to avoid leaking them in the process list.

## 💭 Why I built this

Every "hash this password" question has a right answer that depends on cost
parameters, and most tools either hide them or hard-code them. I wanted one
terminal utility that derives keys with the right KDFs, shows the strength and
entropy, benchmarks how slow each KDF actually is on this machine, and
identifies an unknown hash — with a non-interactive mode for scripts that reads
the password from the environment, not argv.

## ✨ Features

- **KDFs** — PBKDF2 (SHA-256/512), scrypt, HKDF (stdlib); bcrypt, Argon2id (optional)
- **Password strength** — Shannon entropy, rule scoring, common-password check
- **Salt / key generation** (CSPRNG), configurable size
- **Hash verification** and **hash-type identification** (bcrypt / Argon2 / MD5 / …)
- **KDF benchmark** — measure cost per algorithm on this host
- **Password generator** (configurable charset / length)
- **HMAC** signing & verification
- **Portable key export / import** (JSON)
- Non-interactive CLI subcommands: `derive`, `genpass`, `salt`, `identify`, `audit`
- **Wordlist audit** — `okey audit --wordlist FILE --salt HEX --expected HEX` tries each
  candidate against a PBKDF2/scrypt derived key (offline; exit 0 = found, 1 = exhausted)
  (with `--password-env` to avoid argv leakage)
- Interactive menu-driven TUI

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Optional / third-party Python packages:** `argon2-cffi`, `bcrypt`, `pyperclip`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OKey.git
cd OKey
pip install .                 # core tool (PBKDF2 / scrypt / HKDF)
pip install ".[extra]"        # + bcrypt, argon2-cffi, pyperclip
# or: python3 -m okey
```

## 🚀 Usage

```bash
OKey                                                       # interactive menu
OKey derive --password-env PW --algo argon2id --len 32     # derive a key
OKey derive --password-env PW --algo pbkdf2-sha256 --iter 600000 --json
OKey genpass --len 24                                      # generate a password
OKey salt --len 32                                         # random salt
OKey identify '$2b$12$....'                                # identify a hash
```

## 🗂️ Project layout

A Python package (`okey/`): `logging_setup`, `optional_deps`,
`colour_design_system`, `config`, `banner`, `input_helpers`, `strength_engine`,
`salt_generator`, `kdf`, `hmac_signing`, `password_generator`, `key_io`,
`kdf_menu`, the action modules (`action_derive`, `action_strength`,
`action_verify`, `action_benchmark`, `action_salt`, `action_hmac`,
`action_genpass`, `action_import`), `help_screen`, `main_menu`, `cli_support`
and `entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OKey/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
