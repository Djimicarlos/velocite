"""Tests de la porte de qualité."""
import json
import sys
from pathlib import Path

import pytest
import yaml

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))
from quality_gate import verifier  # noqa: E402

SEUILS = {"roc_auc_min": 0.85, "f1_min": 0.55}


def test_accepte_un_bon_modele():
    assert verifier({"roc_auc": 0.90, "f1": 0.60}, SEUILS) == []


def test_accepte_un_modele_pile_au_seuil():
    assert verifier({"roc_auc": 0.85, "f1": 0.55}, SEUILS) == []


@pytest.mark.parametrize("metrics, fautif", [
    ({"roc_auc": 0.80, "f1": 0.60}, "roc_auc"),
    ({"roc_auc": 0.90, "f1": 0.40}, "f1"),
])
def test_refuse_un_modele_sous_un_seuil(metrics, fautif):
    echecs = verifier(metrics, SEUILS)
    assert len(echecs) == 1 and echecs[0].startswith(fautif)


def test_refuse_un_modele_aleatoire():
    assert len(verifier({"roc_auc": 0.5, "f1": 0.33}, SEUILS)) == 2


def test_les_seuils_sont_dans_params_yaml():
    seuils = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["quality"]
    assert 0.5 < seuils["roc_auc_min"] <= 1
    assert 0 < seuils["f1_min"] <= 1


def test_le_modele_entraine_passe_la_porte():
    chemin = RACINE / "metrics.json"
    if not chemin.exists():
        pytest.skip("lancer ./run.sh d'abord")
    seuils = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["quality"]
    assert verifier(json.loads(chemin.read_text()), seuils) == []
