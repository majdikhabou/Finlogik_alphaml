# Production Models Directory

Place your Google Colab exported artifacts here:
- `model.joblib` : Entraîné (ex: XGBoost, Random Forest, Scikit-learn)
- `scaler.joblib` : StandardScaler ou MinMaxScaler si utilisé lors de l'entraînement
- `features.json` : Liste ordonnée des noms de features attendues
- `metadata.json` : Métadonnées du modèle (version, classes, date d'entraînement, etc.)

Le backend vérifiera au démarrage l'existence et la conformité des objets.
