FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1

WORKDIR /app

# Les dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY params.yaml VERSION run.sh ./
COPY data/raw/ data/raw/
COPY src/ src/
COPY app/ app/

# Le modèle est entraîné pendant la construction : même chaîne que la CI, porte de qualité
# comprise (la construction échoue si le modèle est refusé)
RUN ./run.sh

# Le service ne tourne pas en root
RUN useradd --create-home --uid 10001 velocite
USER velocite

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
