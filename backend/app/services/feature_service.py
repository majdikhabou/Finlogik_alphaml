import json
import pandas as pd
import numpy as np
from typing import List, Optional
from pathlib import Path
from app.core.config import settings
from app.core.logging import logger

DEFAULT_FEATURES = [
    "RETURN_1", "RETURN_2", "RETURN_3", "RETURN_5", "RETURN_10", "RETURN_20", "LOG_RETURN_1",
    "DIST_SMA_10", "DIST_SMA_20", "DIST_SMA_50", "DIST_SMA_200", "DIST_EMA_12", "DIST_EMA_26",
    "SMA_RATIO_20_50", "EMA_RATIO_12_26", "MACD_NORM", "MACD_SIGNAL_NORM", "MACD_HIST_NORM",
    "RSI", "ROC_5", "ROC_10", "STOCH_K", "STOCH_D", "CCI", "BB_WIDTH", "BB_POS", "ATR_REL",
    "VOLATILITY_20", "VOLATILITY_RATIO", "ADX", "VOLUME_RATIO", "OBV_RETURN_5", "MFI",
    "BODY_SIZE", "UPPER_SHADOW", "LOWER_SHADOW", "PRICE_RANGE",
    "SPY_RETURN_1", "SPY_RETURN_5", "SPY_VOLATILITY_20", "REL_PERF_SPY_5"
]

class FeatureService:
    def __init__(self, features_path: Optional[str] = None):
        path = features_path or settings.FEATURES_PATH
        self.features_file = settings.get_absolute_path(path)
        self.feature_names: List[str] = self._load_feature_list()

    def _load_feature_list(self) -> List[str]:
        """Loads the expected feature list from JSON file."""
        if not self.features_file.exists():
            logger.warning(f"Features file {self.features_file} not found. Using default stationary features list.")
            return DEFAULT_FEATURES
        try:
            with open(self.features_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                features = data.get("features", [])
                return features if features else DEFAULT_FEATURES
        except Exception as e:
            logger.error(f"Error reading features file: {e}")
            return DEFAULT_FEATURES

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extracts and aligns the exact feature matrix (last row or full history) required by the model.
        """
        df_clean = df.copy()
        
        # Verify required columns exist
        missing = [f for f in self.feature_names if f not in df_clean.columns]
        if missing:
            logger.warning(f"Missing features in DataFrame: {missing}. Filling with 0.0")
            for col in missing:
                df_clean[col] = 0.0
                
        # Reorder and select features
        features_df = df_clean[self.feature_names].copy()
        
        # Handle NaN values
        features_df.ffill(inplace=True)
        features_df.bfill(inplace=True)
        features_df.fillna(0.0, inplace=True)
        
        return features_df

    def extract_latest_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Extracts the single latest feature row as a 2D numpy array ready for predict().
        """
        features_df = self.extract_features(df)
        latest_row = features_df.iloc[[-1]].values
        return latest_row
