#!/usr/bin/env python3
"""Chiffre une maquette HTML : lien personnel, expirant, filigrane au nom du client.
Usage: protect.py plain.html "Nom client" AAAA-MM-JJ out/index.html [cle_existante]  -> affiche #k=...
Pour mettre a jour une maquette deja envoyee, repasser sa cle (sans #k=) pour garder le meme lien."""
import sys, os, json, base64, html, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
src, name, exp, out = sys.argv[1:5]
b64 = lambda b: base64.urlsafe_b64encode(b).decode().rstrip("=")
ub = lambda t: base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))
key = ub(sys.argv[5].replace("#k=", "")) if len(sys.argv) > 5 else AESGCM.generate_key(256); iv = os.urandom(12)
data = json.dumps({"exp": exp, "html": open(src, encoding="utf-8").read()}).encode()
ct = AESGCM(key).encrypt(iv, data, None)
d = datetime.date.fromisoformat(exp)
mois = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
exp_fr = f"{d.day} {mois[d.month-1]} {d.year}"
slug = os.path.basename(os.path.dirname(os.path.abspath(out)))
N = html.escape(name)
page = open(os.path.join(os.path.dirname(__file__), "loader.html"), encoding="utf-8").read()
page = (page.replace("__NAME__", N).replace("__NAMEJS__", json.dumps(name))
        .replace("__EXP__", exp).replace("__EXPFR__", exp_fr).replace("__SLUG__", slug)
        .replace("__IV__", b64(iv)).replace("__CT__", base64.b64encode(ct).decode()))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
open(out, "w", encoding="utf-8").write(page)
print("#k=" + b64(key))
