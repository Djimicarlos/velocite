# Changelog

Toutes les évolutions notables du projet. Format inspiré de
[Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions selon
[Semantic Versioning](https://semver.org/lang/fr/).

## [1.1.0] - 2026-12-06

Évolution du modèle : des arbres moins profonds (un seul réglage changé).

### Modifié
- `train.max_depth` : 8 → 4 dans `params.yaml`.
- Tests : `httpx` remplacé par `httpx2==2.18.0`, le client que Starlette recommande pour
  `TestClient` (supprime l'avertissement de dépréciation ; aucun effet sur le modèle).

### Métriques avant / après (même jeu de test, 269 relevés)

| Version | max_depth | accuracy | F1 | ROC AUC |
|---|---|---|---|---|
| 1.0.0 (avant) | 8 | 0.7807 | 0.5874 | 0.8588 |
| 1.1.0 (après) | 4 | 0.7658 | 0.5882 | 0.8628 |
| Écart | | -0.0149 | +0.0008 | +0.0040 |

Porte de qualité : acceptée (ROC AUC ≥ 0.85, F1 ≥ 0.55). Gain faible mais modèle plus simple :
gardée en service. Retour arrière : `VELOCITE_VERSION=1.0.0 docker compose up -d`.

## [1.0.0] - 2026-12-06

Le prototype du data scientist devient un service reproductible, testé et conteneurisé.

### Métriques (jeu de test, 269 relevés)

| accuracy | F1 | ROC AUC |
|---|---|---|
| 0.7807 | 0.5874 | 0.8588 |

Modèle : `RandomForestClassifier(n_estimators=200, max_depth=8, class_weight="balanced")`.

### Ajouté
- `run.sh` : contrôle md5 des données → préparation → entraînement → évaluation → porte de qualité.
- Porte de qualité (`src/quality_gate.py`) : ROC AUC ≥ 0.85 et F1 ≥ 0.55 (`params.yaml`).
- Tests pytest des données, de la porte de qualité et de l'API.
- CI GitHub Actions (lint ruff, `./run.sh`, `pytest`) ; hook pre-commit ; Dependabot.
- `Dockerfile` (python:3.12-slim, non-root), `compose.yaml` avec healthcheck, publication GHCR.
- `VERSION`, renvoyée par `/health`.

### Corrigé
- Métriques différentes à chaque lancement : graines du découpage et du modèle lues dans `params.yaml`.
- Dépendances non épinglées.
- API : valeurs inconnues (`"meteo": "neige"`) → 422 au lieu de 500 ; valeurs hors bornes
  (`"heure": 25`) refusées.
- Encodage dupliqué entre l'entraînement et la prédiction.
