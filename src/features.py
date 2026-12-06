"""Encodage des relevés, partagé par l'entraînement, la prédiction et l'API.

Un seul endroit pour l'encodage : l'entraînement et le service encodent forcément pareil.
"""
METEO = {"soleil": 0, "nuageux": 1, "pluie": 2}
JOURS = {"lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4,
         "samedi": 5, "dimanche": 6}
EVENEMENT = {"aucun": 0, "concert": 1, "spectacle": 2}

COLONNES = ["heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
            "temperature", "velos_dispo", "evenement_arena"]
CIBLE = "vide_dans_1h"


def encoder(df):
    """Renvoie les colonnes du modèle, encodées en nombres."""
    X = df[COLONNES].copy()
    X["meteo"] = X["meteo"].map(METEO)
    X["jour_semaine"] = X["jour_semaine"].map(JOURS)
    X["evenement_arena"] = X["evenement_arena"].map(EVENEMENT)
    if X.isna().any().any():
        raise ValueError("valeur inconnue dans meteo, jour_semaine ou evenement_arena")
    return X
