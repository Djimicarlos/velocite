# VéloCité : la station de l'Accor Arena sera-t-elle vide dans l'heure ?

[![CI](https://github.com/Djimicarlos/velocite/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Djimicarlos/velocite/actions/workflows/ci.yml)
[![Publication GHCR](https://github.com/Djimicarlos/velocite/actions/workflows/release.yml/badge.svg)](https://github.com/Djimicarlos/velocite/actions/workflows/release.yml)

TP maison du cours MLOps (aivancity, PGE3). Point de départ : le prototype d'un data scientist,
qui « marche sur son PC ». Ce dépôt en fait un service **versionné, reproductible, testé, vérifié
par une CI, conteneurisé et livré en deux versions** (`v1.0.0`, `v1.1.0`).

> **Note : travail réalisé seul.** Ce TP prévu en binôme a été fait par une seule personne
> (compte GitHub `Djimicarlos`). Le flux demandé a quand même été suivi pour chaque étape : une
> branche par correction, une pull request testée par la CI, puis une fusion dans `main`
> ([7 pull requests](https://github.com/Djimicarlos/velocite/pulls?q=is%3Apr+is%3Amerged)).
> Faute de second membre, ces pull requests ont été relues et fusionnées par leur auteur.

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle s'occupe de la
station de **Paris-Bercy, devant l'Accor Arena** (12e). À la sortie d'un concert, des centaines de
spectateurs cherchent un vélo en même temps ; le week-end, Bercy Village et le parc de Bercy
attirent du monde. L'équipe veut prévoir **si la station sera vide dans l'heure**, pour y envoyer
un camion de vélos à l'avance.

### Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 novembre, programmation de
  l'Accor Arena, météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, licence CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible. Ce ne sont **pas** des données d'un opérateur de
  vélos. `src/generer_donnees.py` les recrée à l'identique (même md5).

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` |
| `temperature` | température de l'heure, en °C |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Structure

```
params.yaml                 tous les réglages : md5 des données, graines, modèle, seuils, API
run.sh                      la chaîne complète (s'arrête à la première erreur)
VERSION, CHANGELOG.md       version livrée et historique des versions
src/check_data.py           1. contrôle de l'empreinte md5 des données
src/prepare.py              2. encodage + découpage -> data/processed/
src/train.py                3. entraînement -> models/model.pkl
src/evaluate.py             4. évaluation -> metrics.json
src/quality_gate.py         5. porte de qualité (refuse un modèle sous les seuils)
src/features.py             encodage partagé (entraînement, prédiction, API)
src/predict.py              prédiction sur un CSV
src/generer_donnees.py      recrée releves.csv (déjà fait)
app/main.py                 API FastAPI (/health, /predict)
tests/                      tests pytest : données, porte de qualité, API
Dockerfile, compose.yaml    conteneur (non-root) et lancement avec healthcheck
.github/workflows/ci.yml    CI : lint, ./run.sh, pytest à chaque push et PR
.github/workflows/release.yml  publication de l'image sur GHCR à chaque étiquette v*
```

## Tout relancer depuis un poste neuf

Prérequis : Git, Python 3.12, Docker. Sous Windows, lancer les commandes `./run.sh` dans
**Git Bash**.

```bash
git clone https://github.com/Djimicarlos/velocite.git
cd velocite

python3.12 -m venv .venv               # Windows : py -3.12 -m venv .venv
source .venv/bin/activate              # Windows (Git Bash) : source .venv/Scripts/activate
pip install -r requirements.txt

./run.sh                               # md5 -> prepare -> train -> evaluate -> porte de qualité
pytest                                 # tests données, porte de qualité, API
python src/predict.py data/raw/releves.csv   # les 10 relevés les plus à risque

uvicorn app.main:app --port 8000       # API en local : http://127.0.0.1:8000/docs
```

Avec Docker (le modèle est entraîné pendant la construction de l'image) :

```bash
docker compose up -d --build           # construit velocite:<version> et lance l'API
docker compose ps                      # attendre « healthy »
curl http://127.0.0.1:8000/health
docker compose down
```

Outils de développement (facultatif) : `pip install -r requirements-dev.txt && pre-commit install`.

## Résultats

### Métriques (jeu de test : 269 relevés, 54 « vide »)

| Version | Réglage | accuracy | F1 | ROC AUC |
|---|---|---|---|---|
| v1.0.0 | `max_depth: 8` | 0.7807 | 0.5874 | 0.8588 |
| v1.1.0 | `max_depth: 4` | 0.7658 | 0.5882 | **0.8628** |

### Preuve qu'elles ne changent plus

Deux `./run.sh` de suite, en local (Windows), pour chaque version :

```
# v1.0.0
$ ./run.sh | tail -2
{'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
Modèle accepté : roc_auc 0.8588 >= 0.85, f1 0.5874 >= 0.55
$ ./run.sh | tail -2
{'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
Modèle accepté : roc_auc 0.8588 >= 0.85, f1 0.5874 >= 0.55

# v1.1.0
$ ./run.sh | tail -2
{'accuracy': 0.7658, 'f1': 0.5882, 'roc_auc': 0.8628}
Modèle accepté : roc_auc 0.8628 >= 0.85, f1 0.5882 >= 0.55
$ ./run.sh | tail -2
{'accuracy': 0.7658, 'f1': 0.5882, 'roc_auc': 0.8628}
Modèle accepté : roc_auc 0.8628 >= 0.85, f1 0.5882 >= 0.55
```

La CI (Linux, Python 3.12) trouve exactement les mêmes valeurs. Un clone neuf du dépôt donne aussi
les mêmes valeurs, et `git status` reste propre après `./run.sh` (vérifié aussi dans la CI). Avec le kit de départ, trois lancements donnaient trois
résultats : ROC AUC 0.8629, puis 0.8653, puis 0.9013.

### Porte de qualité : des seuils justifiés

Les seuils sont dans `params.yaml` (`quality`) ; `run.sh` s'arrête avec le code 1 si le modèle
passe dessous, donc la CI devient rouge et l'image Docker ne se construit pas.

- **`roc_auc_min: 0.85`** : une règle de bon sens, « moins il reste de vélos, plus le risque est
  grand » (classer les relevés par `velos_dispo` seul), donne déjà **AUC 0.851** sur ce jeu de test.
  Un modèle sous ce niveau n'apporte rien de plus que cette règle : on ne le livre pas.
- **`f1_min: 0.55`** : prédire « toujours vide » donne F1 0.33 ; la meilleure règle à seuil sur
  `velos_dispo` donne 0.59. On exige nettement mieux que le trivial, avec un peu de marge parce
  que le jeu de test est petit (54 cas « vide » : un seul cas de plus ou de moins fait bouger le
  F1 d'environ 0.01).

La porte refuse bien un modèle moins bon. Avec `max_depth: 10` :
`MODÈLE REFUSÉ par la porte de qualité : roc_auc = 0.8492 < 0.85` (code de sortie 1).

### Intégration continue

Le badge en haut de cette page affiche l'état du dernier passage sur `main`. Le workflow
`ci.yml` lance deux jobs à chaque push et à chaque pull request : **Lint** (ruff) et **Chaîne +
tests** (`./run.sh`, `pytest -v`, puis le contrôle que le dépôt reste propre).

### Docker et API (v1.0.0)

```
$ docker compose ps
NAME             IMAGE            COMMAND                  SERVICE   CREATED         STATUS                   PORTS
velocite-api-1   velocite:1.0.0   "uvicorn app.main:ap…"   api       7 seconds ago   Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp

$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.0.0"}
```

Sortie de concert, un mardi soir de pluie, 3 vélos restants :

```
$ curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"risque":0.74,"vide_dans_1h":true,"version":"1.0.0"}
```

Le même relevé avec `"meteo": "neige"` est refusé (422, et non plus 500) :

```
$ curl -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"neige","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige","ctx":{"expected":"'soleil', 'nuageux' or 'pluie'"}}]}
HTTP 422
```

`"heure": 25` → `HTTP 422` également.

## Deux versions : v1.0.0 → v1.1.0

La v1.1.0 change **un seul réglage** dans `params.yaml` : `train.max_depth` passe de 8 à 4 (des
arbres moins profonds). Le changement a suivi le même chemin que le reste : une branche, une pull
request testée par la CI, puis le fichier `VERSION` à 1.1.0, le `CHANGELOG.md`, l'étiquette
`v1.1.0` et l'image `velocite:1.1.0`. La porte de qualité l'accepte
(`roc_auc 0.8628 >= 0.85, f1 0.5882 >= 0.55`) et deux `./run.sh` de suite donnent les mêmes
valeurs.

**La v1.1.0 est-elle meilleure ?** Un peu : ROC AUC 0.8628 contre 0.8588 et F1 0.5882 contre
0.5874, avec des arbres deux fois moins profonds, donc un modèle plus simple et moins exposé au
sur-apprentissage. L'accuracy baisse un peu (0.766 contre 0.781), et sur 269 relevés le gain reste
dans le bruit.
**La garderiez-vous en service ?** Oui : elle classe un peu mieux les heures à risque (c'est ce
qui compte pour décider où envoyer le camion), son F1 est au moins égal et elle est plus simple.
On revient à la v1.0.0 en une commande si le terrain dit le contraire.

### Passer d'une version à l'autre

Les deux images existent, chacune construite depuis son étiquette Git :

```
$ docker images velocite
REPOSITORY   TAG       IMAGE ID       SIZE
velocite     1.1.0     c409bff801d8   696MB
velocite     1.0.0     c32774b8c392   698MB
```

On lance la 1.1.0, puis on revient à la 1.0.0 ; `/health` dit quelle version répond :

```
$ VELOCITE_VERSION=1.1.0 docker compose up -d
$ docker compose ps
NAME             IMAGE            STATUS
velocite-api-1   velocite:1.1.0   Up 5 seconds (healthy)
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.1.0"}
$ curl -X POST http://127.0.0.1:8000/predict ... (sortie de concert)
{"risque":0.749,"vide_dans_1h":true,"version":"1.1.0"}
$ curl -X POST http://127.0.0.1:8000/predict ... ("meteo": "neige")
HTTP 422
$ docker compose exec api whoami
velocite

$ VELOCITE_VERSION=1.0.0 docker compose up -d
$ docker compose ps
NAME             IMAGE            STATUS
velocite-api-1   velocite:1.0.0   Up 5 seconds (healthy)
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.0.0"}
$ curl -X POST http://127.0.0.1:8000/predict ... (sortie de concert)
{"risque":0.74,"vide_dans_1h":true,"version":"1.0.0"}
$ curl -X POST http://127.0.0.1:8000/predict ... ("meteo": "neige")
HTTP 422
$ docker compose exec api whoami
velocite
```

Pour reconstruire une version précise depuis Git :
`git checkout v1.0.0 && docker build -t velocite:1.0.0 .` (même chose avec `v1.1.0`), ou
`docker pull ghcr.io/djimicarlos/velocite:1.0.0`.

## Défauts trouvés

| # | Défaut | Cause | Correction |
|---|---|---|---|
| 1 | Les métriques changent à chaque lancement (AUC 0.863, 0.865, 0.901…) | `train_test_split` sans `random_state` : `prepare.seed` de `params.yaml` n'était jamais lu, le découpage change à chaque fois | `random_state=p["seed"]` dans `src/prepare.py` |
| 2 | Même découpage, modèle quand même différent | `RandomForestClassifier` sans `random_state` : `train.seed` jamais lu | `random_state=params["seed"]` dans `src/train.py` |
| 3 | L'installation ne serait pas la même dans six mois ou sur une autre machine | `requirements.txt` sans aucune version : `pip` prend la dernière version de chaque paquet | Versions épinglées avec `==` (testées en Python 3.12) ; outils de dev à part dans `requirements-dev.txt` |
| 4 | Rien ne détecte un fichier de données modifié | Aucune empreinte des données | md5 dans `params.yaml`, vérifié par `src/check_data.py` (en Python, `hashlib` : marche sous Linux, Mac, Windows et dans la CI) et par `tests/test_data.py` |
| 5 | La chaîne se lance à la main, étape par étape, et continue après une erreur | Pas de script unique | `run.sh` (`set -euo pipefail`) : md5 → prepare → train → evaluate → porte de qualité |
| 6 | Rien n'empêche de livrer un modèle moins bon sans s'en rendre compte | Aucune vérification des métriques | Seuils ROC AUC et F1 dans `params.yaml` (justifiés plus haut), `src/quality_gate.py` arrête `run.sh` ; la CI et le build Docker échouent donc aussi |
| 7 | `"meteo": "neige"` fait planter l'API : **500** Internal Server Error | `meteo: str` accepte n'importe quel texte, puis `METEO["neige"]` lève un `KeyError` dans l'encodage | Valeurs autorisées déclarées avec `Literal[...]` dans le modèle Pydantic : **422** avec un message clair, avant d'appeler le modèle |
| 8 | `"heure": 25`, `velos_dispo: -4`, un champ inconnu… sont acceptés et donnent une prédiction absurde (200) | Aucune borne sur les champs numériques | `Field(ge=0, le=23)` pour l'heure, `0..35` pour les vélos, `Literal[0, 1]` pour les indicateurs, `extra="forbid"` : 422 |
| 9 | `/health` ne dit pas quelle version répond | La version n'existait nulle part | Fichier `VERSION`, renvoyé par `/health` (et par `/predict`) |
| 10 | L'encodage est copié dans `prepare.py` et dans `predict.py` : si l'un change, le service n'encode plus comme l'entraînement | Code dupliqué | Un seul module, `src/features.py`, utilisé par l'entraînement, `predict.py` et l'API ; une valeur inconnue y lève une erreur au lieu d'un `NaN` silencieux |
| 11 | L'API ne démarre que lancée depuis la racine du projet | `sys.path.append("src")` et `models/model.pkl` relatifs au dossier courant | Chemins calculés depuis l'emplacement de `app/main.py` |
| 12 | Les tests de l'API ne testaient rien | `test_predict` et `test_refuse_une_meteo_inconnue` faisaient `pytest.skip` | Tests complétés + 10 cas invalides paramétrés + champs manquants ; tests des données et de la porte de qualité ajoutés |
| 13 | Fichiers ouverts sans être refermés (`open(...)` dans `pickle.load`, `json.dump`, `yaml.safe_load`) | Pas de `with` | `with open(...) as f:` partout |
| 14 | Sous Windows, `generer_donnees.py` produit un fichier différent (autre md5) | pandas écrit les fins de ligne du système (CRLF sous Windows) | `lineterminator="\n"` ; `.gitattributes` empêche aussi git de convertir les CSV |

## Bonus

- **ruff + pre-commit** : `ruff` repère les erreurs et le code mal rangé (imports, variables
  inutilisées…) ; `.pre-commit-config.yaml` le lance à chaque `git commit`, et le job **Lint** de
  la CI le relance pour ceux qui n'ont pas installé le hook.
- **Dependabot** : `.github/dependabot.yml` surveille chaque semaine `requirements.txt` et les
  actions GitHub, et ouvre une pull request (testée par la CI) quand une nouvelle version sort,
  sans casser l'épinglage.
- **Image non-root** : le `Dockerfile` crée l'utilisateur `velocite` et passe dessus (`USER`) ; une
  faille dans l'API ne donne pas les droits root dans le conteneur.
  `docker compose exec api whoami` → `velocite`.
- **Publication sur GHCR** : `.github/workflows/release.yml` construit l'image à chaque étiquette
  `v*` et la publie sur `ghcr.io/djimicarlos/velocite` avec le jeton automatique
  `secrets.GITHUB_TOKEN` (aucun secret créé). On peut ainsi lancer une version précise sans
  recompiler : `docker pull ghcr.io/djimicarlos/velocite:1.0.0`.
