"""Prépare les données : encodage, découpage entraînement / test."""
import os

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from features import CIBLE, encoder

with open("params.yaml") as f:
    params = yaml.safe_load(f)
p = params["prepare"]

df = pd.read_csv(params["data"]["path"])
data = encoder(df)
data[CIBLE] = df[CIBLE]

train, test = train_test_split(data, test_size=p["test_size"], stratify=data[CIBLE],
                               random_state=p["seed"])

os.makedirs("data/processed", exist_ok=True)
train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)
print("train :", train.shape, "test :", test.shape)
