"""Tests sur les données brutes : empreinte, schéma, domaines de valeurs."""
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))
from check_data import md5  # noqa: E402
from features import EVENEMENT, JOURS, METEO  # noqa: E402

PARAMS = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))
CHEMIN = RACINE / PARAMS["data"]["path"]


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(CHEMIN)


def test_empreinte_md5_inchangee():
    assert md5(CHEMIN) == PARAMS["data"]["md5"]


def test_colonnes_attendues(df):
    assert list(df.columns) == ["date_heure", "heure", "jour_semaine", "vacances_scolaires",
                                "jour_ferie", "meteo", "temperature", "velos_dispo",
                                "evenement_arena", "evenement_nom", "vide_dans_1h"]


def test_un_releve_par_heure(df):
    assert len(df) == 1344                       # 56 jours x 24 heures
    assert df["date_heure"].is_unique
    dates = pd.to_datetime(df["date_heure"])
    assert (dates.diff().dropna() == pd.Timedelta(hours=1)).all()


def test_pas_de_valeur_manquante(df):
    assert df.drop(columns=["evenement_nom"]).notna().all().all()


def test_domaines_de_valeurs(df):
    assert df["heure"].between(0, 23).all()
    assert df["velos_dispo"].between(0, 35).all()
    assert df["temperature"].between(-30, 50).all()
    assert set(df["meteo"]) <= set(METEO)
    assert set(df["jour_semaine"]) <= set(JOURS)
    assert set(df["evenement_arena"]) <= set(EVENEMENT)
    for col in ("vacances_scolaires", "jour_ferie", "vide_dans_1h"):
        assert set(df[col]) <= {0, 1}


def test_evenement_nomme_seulement_les_soirs_d_evenement(df):
    avec_evenement = df["evenement_arena"] != "aucun"
    assert df.loc[avec_evenement, "evenement_nom"].notna().all()
    assert df.loc[~avec_evenement, "evenement_nom"].isna().all()
    assert df.loc[avec_evenement, "heure"].between(18, 23).all()


def test_cible_ni_vide_ni_triviale(df):
    assert 0.05 < df["vide_dans_1h"].mean() < 0.5
