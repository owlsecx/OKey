# OKey — Key Derivation & Password Hashing
# Derives cryptographic keys from passwords using PBKDF2, scrypt, HKDF
# (standard library) and, when available, bcrypt and Argon2. Includes a
# password-strength meter, salt generation, hash verification, a KDF
# benchmark, a password generator, HMAC signing/verification, hash-type
# identification and portable JSON key export/import. Standard library
# only; bcrypt / argon2-cffi / pyperclip are optional.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
