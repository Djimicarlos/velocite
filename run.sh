#!/usr/bin/env bash
# Enchaîne toute la chaîne : contrôle des données -> préparation -> entraînement -> évaluation
# -> porte de qualité.
# S'arrête à la première erreur. À lancer depuis la racine du projet : ./run.sh
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"
export PYTHONUTF8=1   # accents corrects aussi dans un terminal Windows

echo "== 1/5 Contrôle des données (md5)"
"$PYTHON" src/check_data.py
echo "== 2/5 Préparation"
"$PYTHON" src/prepare.py
echo "== 3/5 Entraînement"
"$PYTHON" src/train.py
echo "== 4/5 Évaluation"
"$PYTHON" src/evaluate.py
echo "== 5/5 Porte de qualité"
"$PYTHON" src/quality_gate.py
