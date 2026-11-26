#!/usr/bin/env python3
"""Définit le mot de passe d'accès du mode maintenance (stocke uniquement une empreinte PBKDF2, jamais le mot de passe).

Usage :  python3 tools/set-maintenance-password.py            (le mot de passe est demandé, sans écho)
         puis  python3 tools/build.py
"""
import getpass, hashlib, json, os, secrets, sys

ITER = 200_000
pwd = sys.argv[1] if len(sys.argv) > 1 else getpass.getpass("Mot de passe d'accès : ")
if len(pwd) < 8:
    sys.exit("Mot de passe trop court (8 caractères minimum).")
salt = secrets.token_hex(16)
h = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt.encode("utf-8"), ITER, dklen=32).hex()
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maintenance.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump({"salt": salt, "iterations": ITER, "hash": h}, f, indent=2)
    f.write("\n")
print("Empreinte enregistrée dans", path)
