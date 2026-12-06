"""Vérifie l'empreinte md5 des données brutes avant tout calcul.

Fait en Python (hashlib) : marche pareil sous Linux, Mac, Windows et dans la CI.
Usage : python src/check_data.py
"""
import hashlib
import sys

import yaml


def md5(chemin):
    h = hashlib.md5()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


if __name__ == "__main__":
    with open("params.yaml") as f:
        params = yaml.safe_load(f)["data"]
    obtenu = md5(params["path"])
    if obtenu != params["md5"]:
        print(f"ERREUR : {params['path']} a changé (md5 {obtenu}, attendu {params['md5']})")
        sys.exit(1)
    print(f"Données OK : {params['path']} (md5 {obtenu})")
