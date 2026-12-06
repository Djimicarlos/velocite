"""Porte de qualité : refuse un modèle dont les métriques passent sous les seuils.

Usage : python src/quality_gate.py   (lit metrics.json et params.yaml, code de sortie 1 si refus)
"""
import json
import sys

import yaml


def verifier(metrics, seuils):
    """Renvoie la liste des seuils non atteints (vide si le modèle est accepté)."""
    echecs = []
    for nom in ("roc_auc", "f1"):
        minimum = seuils[f"{nom}_min"]
        if metrics[nom] < minimum:
            echecs.append(f"{nom} = {metrics[nom]} < {minimum}")
    return echecs


if __name__ == "__main__":
    with open("metrics.json") as f:
        metrics = json.load(f)
    with open("params.yaml") as f:
        seuils = yaml.safe_load(f)["quality"]
    echecs = verifier(metrics, seuils)
    if echecs:
        print("MODÈLE REFUSÉ par la porte de qualité : " + " ; ".join(echecs))
        sys.exit(1)
    print(f"Modèle accepté : roc_auc {metrics['roc_auc']} >= {seuils['roc_auc_min']}, "
          f"f1 {metrics['f1']} >= {seuils['f1_min']}")
