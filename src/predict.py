"""Prédit le risque « station vide dans l'heure » pour un fichier CSV de relevés.

Usage : python src/predict.py data/raw/releves.csv
"""
import pickle
import sys

import pandas as pd

from features import encoder


def preparer(df, colonnes_modele):
    """Encode un DataFrame de relevés comme à l'entraînement."""
    return encoder(df)[list(colonnes_modele)]


def charger_modele(chemin="models/model.pkl"):
    with open(chemin, "rb") as f:
        return pickle.load(f)


if __name__ == "__main__":
    model = charger_modele()
    df = pd.read_csv(sys.argv[1])
    X = preparer(df, model.feature_names_in_)
    df["risque"] = model.predict_proba(X)[:, 1].round(3)
    print(df[["date_heure", "evenement_nom", "velos_dispo", "risque"]]
          .sort_values("risque", ascending=False).head(10).to_string(index=False))
