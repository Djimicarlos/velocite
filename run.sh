#!/usr/bin/env bash
# Enchaîne toute la chaîne : contrôle des données -> préparation -> entraînement -> évaluation.
# S'arrête à la première erreur. À lancer depuis la racine du projet : ./run.sh
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"

echo "== 1/4 Contrôle des données (md5)"
"$PYTHON" src/check_data.py
echo "== 2/4 Préparation"
"$PYTHON" src/prepare.py
echo "== 3/4 Entraînement"
"$PYTHON" src/train.py
echo "== 4/4 Évaluation"
"$PYTHON" src/evaluate.py
