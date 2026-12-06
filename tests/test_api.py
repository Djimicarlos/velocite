"""Tests de l'API.

À lancer après l'entraînement : l'API charge models/model.pkl à son démarrage.
Lancer : pytest tests/test_api.py -v   (depuis la racine du projet)
"""
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))  # pour que « from app.main import app » fonctionne

# Un relevé valide : sortie de concert, mardi soir de pluie, 3 vélos restants.
RELEVE = {"heure": 22, "jour_semaine": "mardi", "vacances_scolaires": 0, "jour_ferie": 0,
          "meteo": "pluie", "temperature": 9.5, "velos_dispo": 3,
          "evenement_arena": "concert"}


@pytest.fixture(scope="module")
def api():
    """Un faux client HTTP qui appelle l'API sans lancer uvicorn."""
    from fastapi.testclient import TestClient

    from app.main import app
    return TestClient(app)


def test_health(api):
    reponse = api.get("/health")
    assert reponse.status_code == 200
    assert reponse.json()["status"] == "ok"


def test_health_renvoie_la_version(api):
    version = (RACINE / "VERSION").read_text().strip()
    assert api.get("/health").json()["version"] == version


def test_predict(api):
    reponse = api.post("/predict", json=RELEVE)
    assert reponse.status_code == 200
    corps = reponse.json()
    assert 0 <= corps["risque"] <= 1
    assert isinstance(corps["vide_dans_1h"], bool)


def test_sortie_de_concert_plus_risquee_qu_une_nuit_calme(api):
    nuit = RELEVE | {"heure": 3, "evenement_arena": "aucun", "velos_dispo": 30}
    risque_concert = api.post("/predict", json=RELEVE).json()["risque"]
    risque_nuit = api.post("/predict", json=nuit).json()["risque"]
    assert risque_concert > risque_nuit


def test_refuse_une_meteo_inconnue(api):
    reponse = api.post("/predict", json=RELEVE | {"meteo": "neige"})
    assert reponse.status_code == 422


@pytest.mark.parametrize("modif", [
    {"heure": 25},
    {"heure": -1},
    {"velos_dispo": -4},
    {"velos_dispo": 36},
    {"jour_semaine": "funday"},
    {"evenement_arena": "match"},
    {"vacances_scolaires": 2},
    {"jour_ferie": "oui"},
    {"temperature": "chaud"},
    {"champ_inconnu": 1},
])
def test_refuse_les_releves_invalides(api, modif):
    assert api.post("/predict", json=RELEVE | modif).status_code == 422


@pytest.mark.parametrize("champ", list(RELEVE))
def test_refuse_un_champ_manquant(api, champ):
    incomplet = {k: v for k, v in RELEVE.items() if k != champ}
    assert api.post("/predict", json=incomplet).status_code == 422
