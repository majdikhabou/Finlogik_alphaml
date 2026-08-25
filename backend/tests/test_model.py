import pytest
import numpy as np
from app.services.model_service import model_service

def test_model_loading():
    model_service.load_model()
    assert model_service.is_loaded is True
    assert model_service.model is not None
    assert len(model_service.features) > 0

def test_model_prediction():
    model_service.load_model()
    dummy_features = np.random.randn(1, len(model_service.features))
    pred = model_service.predict(dummy_features)
    assert len(pred) == 1
    
    probas = model_service.predict_proba(dummy_features)
    assert probas.shape[0] == 1
    assert probas.shape[1] >= 2
