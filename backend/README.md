# Backend FastAPI — Détection de Signaux de Trading & Prédiction

Backend Python professionnel construit avec FastAPI, yfinance, scikit-learn / XGBoost et Pydantic pour alimenter le tableau de bord React de détection de signaux de trading et prédiction des marchés financiers.

---

## 🛠️ Stack Technique

- **Python** : 3.11+
- **Framework REST** : FastAPI + Uvicorn
- **Configuration** : Pydantic / Pydantic Settings
- **Finance & Data** : `yfinance`, `pandas`, `numpy`
- **Machine Learning** : `scikit-learn`, `joblib`, `xgboost`
- **Tests & Qualité** : `pytest`, `httpx`

---

## 📁 Structure du Projet

```text
backend/
├── app/
│   ├── main.py                          # Point d'entrée FastAPI, middleware CORS & Exception Handlers
│   ├── api/
│   │   └── routes/
│   │       ├── health.py                # Status de l'API & du modèle IA
│   │       ├── stocks.py                # Historique yfinance et métriques live
│   │       ├── predictions.py           # Inférence ML & prédictions J+X
│   │       ├── comparison.py            # Comparaison multi-titres & matrice de corrélation
│   │       └── sectors.py               # Statistiques & performances sectorielles
│   ├── core/
│   │   ├── config.py                    # Variables d'environnement typées avec Pydantic Settings
│   │   └── logging.py                   # Logger centralisé
│   ├── schemas/                         # Modèles Pydantic Request/Response
│   │   ├── stock.py
│   │   ├── prediction.py
│   │   ├── comparison.py
│   │   └── sector.py
│   └── services/                        # Services métiers découplés
│       ├── yahoo_service.py             # Récupération et nettoyage des données Yahoo Finance
│       ├── technical_analysis_service.py# Calcul des indicateurs (RSI, MACD, SMA, EMA, BB, ATR, ADX, VWAP)
│       ├── feature_service.py           # Alignement et extraction des features de production
│       ├── model_service.py             # Chargement unique du modèle .joblib au démarrage (Singleton)
│       ├── prediction_service.py        # Orchestration complète de la pipeline ML
│       ├── risk_service.py              # Risk management (Stop Loss, Take Profit, Risk/Reward)
│       ├── comparison_service.py        # Service de comparaison multi-titres
│       └── sector_service.py            # Service de performance sectorielle
├── models/
│   └── production/                      # Emplacement du modèle exporté depuis Google Colab
│       ├── model.joblib
│       ├── scaler.joblib
│       ├── features.json
│       └── metadata.json
├── tests/                               # Tests unitaires Pytest
├── requirements.txt
├── .env / .env.example
└── README.md
```

---

## 🚀 Installation & Lancement

### 1. Environnement Virtuel

```bash
cd backend
python -m venv .venv

# Sous Windows (PowerShell):
.\.venv\Scripts\activate

# Sous Linux / macOS:
source .venv/bin/activate
```

### 2. Installation des Dépendances

```bash
pip install -r requirements.txt
```

### 3. Configuration de l'Environnement

Vérifiez le fichier `.env` à la racine de `backend/` :

```env
API_PREFIX=/api
CORS_ORIGINS=http://localhost:5173
MODEL_PATH=models/production/model.joblib
SCALER_PATH=models/production/scaler.joblib
FEATURES_PATH=models/production/features.json
METADATA_PATH=models/production/metadata.json
```

### 4. Lancement du Serveur FastAPI

```bash
uvicorn app.main:app --reload --port 8000
```

L'API sera disponible sur : `http://localhost:8000`
Documentation interactive Swagger : `http://localhost:8000/api/docs`

---

## 🤖 Intégration du Modèle Google Colab

Après avoir entraîné votre modèle dans Google Colab :

1. Sauvegardez le modèle et le scaler :
   ```python
   import joblib
   joblib.dump(model, "model.joblib")
   joblib.dump(scaler, "scaler.joblib")
   ```
2. Téléchargez les fichiers suivants :
   - `model.joblib`
   - `scaler.joblib`
   - `features.json`
   - `metadata.json`
3. Placez-les dans le dossier `backend/models/production/`.
4. Au redémarrage du backend, le modèle sera automatiquement chargé en mémoire (charge unique).

---

## 🧪 Lancement des Tests

```bash
pytest
```

---

## 🔌 Endpoints de l'API

- `GET /api/health` : État de santé du serveur.
- `GET /api/health/model` : Vérification du chargement et métadonnées du modèle IA.
- `GET /api/stocks/{ticker}/history` : Historique OHLCV depuis Yahoo Finance.
- `POST /api/predictions` : Inférence ML, signal (BUY/HOLD/SELL), confiance et Risk Management.
- `GET /api/predictions/{ticker}` : Courbe de prédiction J+X avec bornes haute/basse.
- `POST /api/comparison` : Comparaison multi-titres.
- `GET /api/sectors` : Performances et métriques par secteur.
