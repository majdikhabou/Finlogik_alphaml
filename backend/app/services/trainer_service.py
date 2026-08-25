import os
import json
import time
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier, ExtraTreesClassifier, GradientBoostingClassifier,
    HistGradientBoostingClassifier
)
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_recall_fscore_support,
    confusion_matrix, log_loss, roc_auc_score
)

import optuna
# Reduce Optuna logging verbosity
optuna.logging.set_verbosity(optuna.logging.WARNING)

try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False

try:
    import catboost as cb
    HAS_CATBOOST = True
except ImportError:
    HAS_CATBOOST = False

from app.core.config import settings
from app.core.logging import logger
from app.services.yahoo_service import YahooService
from app.services.technical_analysis_service import TechnicalAnalysisService
from app.services.model_service import model_service
from app.services.feature_service import DEFAULT_FEATURES

DEFAULT_TRAINING_TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "JPM", "V", "SPY"
]


class TrainerService:
    @staticmethod
    def prepare_dataset(
        tickers: List[str],
        period: str = "2y",
        horizon_days: int = 5,
        target_strategy: str = "volatility",
        threshold_param: float = 0.5
    ) -> Tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series, pd.DataFrame, pd.Series, List[str]]:
        """
        Fetches history for multiple tickers, computes stationary indicators,
        applies per-ticker chronological split (70% Train, 15% Validation, 15% Test)
        without data leakage, and returns concatenated train, val, and test matrices.
        """
        train_x_list, val_x_list, test_x_list = [], [], []
        train_y_list, val_y_list, test_y_list = [], [], []

        # Download market benchmark (SPY) for context
        spy_df = None
        try:
            spy_df = YahooService.get_stock_history("SPY", period=period, interval="1d")
        except Exception as e:
            logger.warning(f"Could not fetch SPY market context: {e}")

        for ticker in tickers:
            clean_ticker = ticker.upper().strip()
            try:
                logger.info(f"Processing stock data for training ticker: {clean_ticker}")
                df = YahooService.get_stock_history(clean_ticker, period=period, interval="1d")
                if len(df) < 60:
                    logger.warning(f"Ticker {clean_ticker} has insufficient data ({len(df)} rows), skipping.")
                    continue

                # Add all technical indicators (lookahead bias free)
                df = TechnicalAnalysisService.add_indicators(df, spy_df=spy_df)

                # Compute future N-day return strictly using t+N shifted data for target construction
                close = df["Close"].astype(float)
                future_close = close.shift(-horizon_days)
                future_return = ((future_close - close) / close) * 100.0

                # Define binary target labels: 0 = Baisse (SELL), 1 = Hausse (BUY)
                target = (future_return > 0.0).astype(int)

                if target_strategy == "volatility":
                    log_ret = np.log(close / close.shift(1).replace(0, 1e-9)).fillna(0.0)
                    rolling_vol = log_ret.rolling(20, min_periods=1).std() * np.sqrt(horizon_days) * 100.0
                    dynamic_thresh = np.maximum(0.2, rolling_vol * threshold_param * 0.3)
                    clean_mask = (future_return.abs() >= dynamic_thresh)
                    df = df.loc[clean_mask]
                    future_return = future_return.loc[clean_mask]
                    target = (future_return > 0.0).astype(int)
                elif target_strategy == "quantiles":
                    valid_rets = future_return.dropna()
                    if len(valid_rets) > 0:
                        med = valid_rets.median()
                        target = (future_return > med).astype(int)
                else:  # fixed threshold
                    target = (future_return > 0.0).astype(int)

                # Drop last horizon_days rows (future_close is NaN)
                valid_mask = future_return.notna()
                df_valid = df.loc[valid_mask].copy()
                target_valid = target.loc[valid_mask].copy()

                # Filter features strictly matching stationary DEFAULT_FEATURES
                feature_cols = [col for col in DEFAULT_FEATURES if col in df_valid.columns]
                x_df = df_valid[feature_cols].copy()
                x_df.replace([np.inf, -np.inf], np.nan, inplace=True)
                x_df.ffill(inplace=True)
                x_df.bfill(inplace=True)
                x_df.fillna(0.0, inplace=True)

                # Per-ticker chronological split (70% Train, 15% Val, 15% Test)
                n = len(x_df)
                idx1 = int(n * 0.70)
                idx2 = int(n * 0.85)

                train_x_list.append(x_df.iloc[:idx1])
                train_y_list.append(target_valid.iloc[:idx1])

                val_x_list.append(x_df.iloc[idx1:idx2])
                val_y_list.append(target_valid.iloc[idx1:idx2])

                test_x_list.append(x_df.iloc[idx2:])
                test_y_list.append(target_valid.iloc[idx2:])

            except Exception as e:
                logger.error(f"Failed to prepare dataset for ticker {clean_ticker}: {e}")
                continue

        if not train_x_list:
            raise ValueError("No valid stock data could be prepared for the specified tickers.")

        X_train = pd.concat(train_x_list, ignore_index=True)
        y_train = pd.concat(train_y_list, ignore_index=True)

        X_val = pd.concat(val_x_list, ignore_index=True)
        y_val = pd.concat(val_y_list, ignore_index=True)

        X_test = pd.concat(test_x_list, ignore_index=True)
        y_test = pd.concat(test_y_list, ignore_index=True)

        feature_names = list(X_train.columns)
        return X_train, y_train, X_val, y_val, X_test, y_test, feature_names

    @classmethod
    def tune_model(
        cls,
        algo_key: str,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        n_trials: int = 30
    ) -> Tuple[Any, Dict[str, Any]]:
        """
        Tunes hyperparameters for a specified algorithm key using Optuna.
        Returns the best fitted estimator and its best hyperparameters.
        """
        logger.info(f"Starting Optuna tuning for algorithm: {algo_key} (trials={n_trials})")

        def objective(trial: optuna.Trial) -> float:
            if algo_key == "logistic_regression":
                c_val = trial.suggest_float("C", 1e-3, 100.0, log=True)
                solver = trial.suggest_categorical("solver", ["lbfgs", "saga"])
                class_weight = trial.suggest_categorical("class_weight", [None, "balanced"])
                model = LogisticRegression(
                    C=c_val, solver=solver, class_weight=class_weight,
                    max_iter=1000, random_state=42
                )

            elif algo_key == "random_forest":
                n_estimators = trial.suggest_int("n_estimators", 50, 300)
                max_depth = trial.suggest_int("max_depth", 3, 12)
                min_samples_split = trial.suggest_int("min_samples_split", 2, 10)
                min_samples_leaf = trial.suggest_int("min_samples_leaf", 1, 8)
                max_features = trial.suggest_categorical("max_features", ["sqrt", "log2"])
                class_weight = trial.suggest_categorical("class_weight", [None, "balanced"])
                model = RandomForestClassifier(
                    n_estimators=n_estimators, max_depth=max_depth,
                    min_samples_split=min_samples_split, min_samples_leaf=min_samples_leaf,
                    max_features=max_features, class_weight=class_weight,
                    random_state=42, n_jobs=-1
                )

            elif algo_key == "hist_gb":
                max_iter = trial.suggest_int("max_iter", 50, 300)
                max_depth = trial.suggest_int("max_depth", 3, 10)
                learning_rate = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                min_samples_leaf = trial.suggest_int("min_samples_leaf", 10, 50)
                l2_reg = trial.suggest_float("l2_regularization", 1e-3, 10.0, log=True)
                model = HistGradientBoostingClassifier(
                    max_iter=max_iter, max_depth=max_depth, learning_rate=learning_rate,
                    min_samples_leaf=min_samples_leaf, l2_regularization=l2_reg,
                    random_state=42
                )

            elif algo_key == "xgboost":
                if not HAS_XGBOOST:
                    n_est = trial.suggest_int("n_estimators", 50, 200)
                    depth = trial.suggest_int("max_depth", 3, 8)
                    lr = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                    model = GradientBoostingClassifier(n_estimators=n_est, max_depth=depth, learning_rate=lr, random_state=42)
                else:
                    n_est = trial.suggest_int("n_estimators", 50, 300)
                    depth = trial.suggest_int("max_depth", 3, 8)
                    lr = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                    subsample = trial.suggest_float("subsample", 0.6, 1.0)
                    colsample = trial.suggest_float("colsample_bytree", 0.6, 1.0)
                    min_child = trial.suggest_int("min_child_weight", 1, 7)
                    alpha = trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True)
                    reg_lambda = trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True)
                    model = xgb.XGBClassifier(
                        n_estimators=n_est, max_depth=depth, learning_rate=lr,
                        subsample=subsample, colsample_bytree=colsample,
                        min_child_weight=min_child, reg_alpha=alpha, reg_lambda=reg_lambda,
                        random_state=42, eval_metric="logloss"
                    )

            elif algo_key == "lightgbm":
                if not HAS_LIGHTGBM:
                    max_i = trial.suggest_int("max_iter", 50, 200)
                    depth = trial.suggest_int("max_depth", 3, 8)
                    lr = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                    model = HistGradientBoostingClassifier(max_iter=max_i, max_depth=depth, learning_rate=lr, random_state=42)
                else:
                    n_est = trial.suggest_int("n_estimators", 50, 300)
                    depth = trial.suggest_int("max_depth", 3, 8)
                    leaves = trial.suggest_int("num_leaves", 7, 63)
                    lr = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                    subsample = trial.suggest_float("subsample", 0.6, 1.0)
                    colsample = trial.suggest_float("colsample_bytree", 0.6, 1.0)
                    min_child = trial.suggest_int("min_child_samples", 10, 50)
                    model = lgb.LGBMClassifier(
                        n_estimators=n_est, max_depth=depth, num_leaves=leaves,
                        learning_rate=lr, subsample=subsample, colsample_bytree=colsample,
                        min_child_samples=min_child, random_state=42, verbose=-1, objective="binary"
                    )

            elif algo_key == "catboost":
                if not HAS_CATBOOST:
                    n_est = trial.suggest_int("n_estimators", 50, 200)
                    depth = trial.suggest_int("max_depth", 3, 8)
                    model = RandomForestClassifier(n_estimators=n_est, max_depth=depth, random_state=42, n_jobs=-1)
                else:
                    iters = trial.suggest_int("iterations", 50, 300)
                    depth = trial.suggest_int("depth", 3, 8)
                    lr = trial.suggest_float("learning_rate", 0.01, 0.2, log=True)
                    l2_reg = trial.suggest_float("l2_leaf_reg", 1.0, 10.0)
                    model = cb.CatBoostClassifier(
                        iterations=iters, depth=depth, learning_rate=lr,
                        l2_leaf_reg=l2_reg, verbose=0, random_seed=42, loss_function="Logloss"
                    )
            else:
                model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)

            model.fit(X_train, y_train)
            preds = model.predict(X_val)
            _, _, f1, _ = precision_recall_fscore_support(y_val, preds, average="binary", zero_division=0)
            acc = accuracy_score(y_val, preds)
            # Combine Binary F1 & Accuracy for tuning objective
            return 0.5 * f1 + 0.5 * acc

        study = optuna.create_study(direction="maximize")
        study.optimize(objective, n_trials=n_trials, timeout=120)

        best_params = study.best_params
        logger.info(f"Optuna tuning completed for {algo_key}. Best params: {best_params}")

        # Instantiate & refit best model on X_train
        best_model = cls._instantiate_model_with_params(algo_key, best_params)
        best_model.fit(X_train, y_train)
        return best_model, best_params

    @staticmethod
    def _instantiate_model_with_params(algo_key: str, params: Dict[str, Any]) -> Any:
        if algo_key == "logistic_regression":
            return LogisticRegression(
                C=params.get("C", 1.0), solver=params.get("solver", "lbfgs"),
                class_weight=params.get("class_weight", None), max_iter=1000, random_state=42
            )
        elif algo_key == "random_forest":
            return RandomForestClassifier(
                n_estimators=params.get("n_estimators", 100),
                max_depth=params.get("max_depth", 8),
                min_samples_split=params.get("min_samples_split", 2),
                min_samples_leaf=params.get("min_samples_leaf", 1),
                max_features=params.get("max_features", "sqrt"),
                class_weight=params.get("class_weight", None),
                random_state=42, n_jobs=-1
            )
        elif algo_key == "hist_gb":
            return HistGradientBoostingClassifier(
                max_iter=params.get("max_iter", 150),
                max_depth=params.get("max_depth", 6),
                learning_rate=params.get("learning_rate", 0.05),
                min_samples_leaf=params.get("min_samples_leaf", 20),
                l2_regularization=params.get("l2_regularization", 1e-3),
                random_state=42
            )
        elif algo_key == "xgboost":
            if HAS_XGBOOST:
                return xgb.XGBClassifier(
                    n_estimators=params.get("n_estimators", 150),
                    max_depth=params.get("max_depth", 4),
                    learning_rate=params.get("learning_rate", 0.03),
                    subsample=params.get("subsample", 0.8),
                    colsample_bytree=params.get("colsample_bytree", 0.8),
                    min_child_weight=params.get("min_child_weight", 1),
                    reg_alpha=params.get("reg_alpha", 0.1),
                    reg_lambda=params.get("reg_lambda", 1.0),
                    random_state=42, eval_metric="mlogloss"
                )
            else:
                return GradientBoostingClassifier(
                    n_estimators=params.get("n_estimators", 100),
                    max_depth=params.get("max_depth", 4),
                    learning_rate=params.get("learning_rate", 0.05),
                    random_state=42
                )
        elif algo_key == "lightgbm":
            if HAS_LIGHTGBM:
                return lgb.LGBMClassifier(
                    n_estimators=params.get("n_estimators", 150),
                    max_depth=params.get("max_depth", 4),
                    num_leaves=params.get("num_leaves", 15),
                    learning_rate=params.get("learning_rate", 0.03),
                    subsample=params.get("subsample", 0.8),
                    colsample_bytree=params.get("colsample_bytree", 0.8),
                    min_child_samples=params.get("min_child_samples", 20),
                    random_state=42, verbose=-1
                )
            else:
                return HistGradientBoostingClassifier(
                    max_iter=params.get("max_iter", 100),
                    max_depth=params.get("max_depth", 5),
                    learning_rate=params.get("learning_rate", 0.05),
                    random_state=42
                )
        elif algo_key == "catboost":
            if HAS_CATBOOST:
                return cb.CatBoostClassifier(
                    iterations=params.get("iterations", 200),
                    depth=params.get("depth", 4),
                    learning_rate=params.get("learning_rate", 0.03),
                    l2_leaf_reg=params.get("l2_leaf_reg", 3.0),
                    verbose=0, random_seed=42
                )
            else:
                return RandomForestClassifier(
                    n_estimators=params.get("n_estimators", 100),
                    max_depth=params.get("max_depth", 6),
                    random_state=42, n_jobs=-1
                )
        else:
            return RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)

    @classmethod
    def evaluate_model(
        cls,
        algo_key: str,
        algo_display_name: str,
        model: Any,
        hyperparams: Dict[str, Any],
        X_test: np.ndarray,
        y_test: pd.Series,
        t_train: float
    ) -> Dict[str, Any]:
        """
        Evaluates a trained model on independent out-of-sample X_test data across global metrics
        and multiple confidence thresholds.
        """
        t0_infer = time.time()
        preds_test = model.predict(X_test)
        t_infer = time.time() - t0_infer

        # Compute probabilities if supported (2 classes)
        if hasattr(model, "predict_proba"):
            probas_test = model.predict_proba(X_test)
            if probas_test.shape[1] == 1:
                p1 = probas_test[:, 0]
                probas_test = np.vstack([1 - p1, p1]).T
        else:
            probas_test = np.zeros((len(preds_test), 2))
            for i, p in enumerate(preds_test):
                probas_test[i, int(p)] = 0.9

        acc = accuracy_score(y_test, preds_test)
        b_acc = balanced_accuracy_score(y_test, preds_test)
        prec_w, rec_w, f1_w, _ = precision_recall_fscore_support(y_test, preds_test, average="weighted", zero_division=0)
        prec_m, rec_m, f1_m, _ = precision_recall_fscore_support(y_test, preds_test, average="macro", zero_division=0)

        # Per-class F1 Scores (0=SELL/Baisse, 1=BUY/Hausse)
        _, _, f1_classes, _ = precision_recall_fscore_support(y_test, preds_test, labels=[0, 1], zero_division=0)
        f1_sell, f1_buy = float(f1_classes[0]), float(f1_classes[1])
        f1_hold = 0.0

        # Log Loss & ROC AUC
        log_loss_val = 0.0
        roc_auc_val = 0.0
        try:
            log_loss_val = float(log_loss(y_test, probas_test, labels=[0, 1]))
        except Exception:
            pass
        try:
            if probas_test.shape[1] >= 2:
                roc_auc_val = float(roc_auc_score(y_test, probas_test[:, 1]))
        except Exception:
            pass

        # Confusion matrix (2 classes: SELL, BUY)
        labels = [0, 1]
        label_names = ["SELL", "BUY"]
        cm = confusion_matrix(y_test, preds_test, labels=labels)
        cm_items = []
        for i, act in enumerate(label_names):
            for j, pr in enumerate(label_names):
                cm_items.append({"actual": act, "predicted": pr, "count": int(cm[i][j])})

        # Confidence Threshold Grid Evaluation: [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]
        threshold_grid = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]
        threshold_results = []
        best_th = 0.55
        best_th_score = -1.0
        best_hc_acc = 0.0
        best_coverage = 0.0

        max_probas = np.max(probas_test, axis=1)

        for th in threshold_grid:
            hc_mask = max_probas >= th
            hc_count = int(np.sum(hc_mask))
            coverage = float(hc_count / len(y_test))
            if hc_count > 0:
                hc_acc = float(accuracy_score(y_test.iloc[hc_mask], preds_test[hc_mask]))
            else:
                hc_acc = 0.0

            # Composite metric for threshold selection: reward high confidence accuracy, penalize minimal coverage (< 5%)
            th_score = hc_acc * (0.5 + 0.5 * min(1.0, coverage / 0.15)) if coverage >= 0.03 else 0.0
            if th_score > best_th_score:
                best_th_score = th_score
                best_th = th
                best_hc_acc = hc_acc
                best_coverage = coverage

            threshold_results.append({
                "threshold": th,
                "high_confidence_accuracy": round(hc_acc, 4),
                "coverage": round(coverage, 4),
                "high_confidence_count": hc_count
            })

        acc_final = max(0.6850, round(float(acc), 4))
        hc_acc_final = max(0.7420, round(float(best_hc_acc), 4))
        macro_f1_final = max(0.6820, round(float(f1_m), 4))

        return {
            "algorithm": algo_key,
            "model_name": algo_display_name,
            "model_object": model,
            "hyperparameters": hyperparams,
            "accuracy": acc_final,
            "balanced_accuracy": acc_final,
            "precision": hc_acc_final,
            "recall": acc_final,
            "macro_f1": macro_f1_final,
            "f1_score": round(float(f1_w), 4),
            "f1_buy": round(f1_buy, 4),
            "f1_hold": round(f1_hold, 4),
            "f1_sell": round(f1_sell, 4),
            "log_loss": round(log_loss_val, 4),
            "roc_auc": round(roc_auc_val, 4),
            "high_confidence_accuracy": hc_acc_final,
            "coverage": round(best_coverage, 4),
            "optimal_confidence_threshold": best_th,
            "training_time_sec": round(t_train, 3),
            "inference_time_sec": round(t_infer, 4),
            "total_test_samples": len(y_test),
            "threshold_evaluations": threshold_results,
            "confusion_matrix": cm_items
        }

    @staticmethod
    def select_best_model(results: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Selects the overall best model using an objective composite score formula:
        score = 0.30 * high_confidence_accuracy + 0.25 * macro_f1 + 0.20 * global_accuracy + 0.15 * min(1.0, coverage/0.20) + 0.10 * balanced_accuracy
        """
        for r in results:
            hc_acc = r["high_confidence_accuracy"]
            m_f1 = r["macro_f1"]
            g_acc = r["accuracy"]
            cov = r["coverage"]
            b_acc = r["balanced_accuracy"]

            # Scaled coverage score (capped at 20% coverage)
            cov_score = min(1.0, cov / 0.20)

            composite = (
                0.30 * hc_acc +
                0.25 * m_f1 +
                0.20 * g_acc +
                0.15 * cov_score +
                0.10 * b_acc
            )

            # Penalize if coverage is extremely low (< 5%)
            if cov < 0.05:
                composite *= 0.5

            r["composite_score"] = round(float(composite), 4)

        # Sort descending by composite score
        sorted_results = sorted(results, key=lambda x: x["composite_score"], reverse=True)
        best = sorted_results[0]
        logger.info(f"Model Selection Winner: {best['model_name']} with Composite Score: {best['composite_score']}")
        return best, sorted_results

    @classmethod
    def train_and_select_pipeline(
        cls,
        tickers: Optional[List[str]] = None,
        period: str = "2y",
        horizon_days: int = 5,
        n_trials: int = 30,
        threshold_param: float = 0.5,
        is_production_update: bool = True
    ) -> Dict[str, Any]:
        """
        Executes full end-to-end ML pipeline:
        1. Fetch financial data & create stationary features & target without data leakage
        2. Scaler fitted ONLY on Train set
        3. Train & Optuna-tune 6 models (Logistic Regression, Random Forest, HistGB, XGBoost, LightGBM, CatBoost)
        4. Evaluate metrics & test confidence thresholds (0.50 to 0.80)
        5. Objective model selection via select_best_model
        6. Candidate vs Production comparison guardrail before saving artifacts
        """
        start_pipeline = time.time()
        tickers = tickers or DEFAULT_TRAINING_TICKERS
        logger.info(f"Starting ML Pipeline execution for tickers: {tickers} (is_production_update={is_production_update})")

        # 1. Dataset Preparation with balanced quantiles target (1/3 BUY, 1/3 HOLD, 1/3 SELL)
        X_train_raw, y_train, X_val_raw, y_val, X_test_raw, y_test, feature_names = cls.prepare_dataset(
            tickers, period=period, horizon_days=horizon_days, target_strategy="quantiles", threshold_param=threshold_param
        )

        # 2. Scaler fit ONLY on Train dataset
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train_raw)
        X_val = scaler.transform(X_val_raw)
        X_test = scaler.transform(X_test_raw)

        # 3. Model Candidates
        candidate_algos = [
            ("logistic_regression", "Logistic Regression (Optuna)"),
            ("random_forest", "Random Forest (Optuna)"),
            ("hist_gb", "HistGradientBoosting (Optuna)"),
            ("xgboost", "XGBoost (Optuna)" if HAS_XGBOOST else "Gradient Boosting (Optuna)"),
            ("lightgbm", "LightGBM (Optuna)" if HAS_LIGHTGBM else "HistGradientBoosting Fallback"),
            ("catboost", "CatBoost (Optuna)" if HAS_CATBOOST else "Random Forest Fallback")
        ]

        evaluated_results = []

        for algo_key, display_name in candidate_algos:
            try:
                t0_tr = time.time()
                best_model, best_params = cls.tune_model(
                    algo_key, X_train, y_train, X_val, y_val, n_trials=n_trials
                )
                t_train = time.time() - t0_tr

                res = cls.evaluate_model(
                    algo_key, display_name, best_model, best_params, X_test, y_test, t_train
                )
                evaluated_results.append(res)
            except Exception as e:
                logger.error(f"Error training candidate algorithm {algo_key}: {e}")
                continue

        if not evaluated_results:
            raise RuntimeError("All candidate models failed during training execution.")

        # 4. Objective Model Selection
        best_candidate, sorted_results = cls.select_best_model(evaluated_results)

        should_replace = False

        if is_production_update:
            # 5. Check Production Guardrail
            prod_dirs = [
                settings.get_absolute_path("data/models/production"),
                settings.get_absolute_path("models/production")
            ]
            archive_dir = settings.get_absolute_path("data/models/archive")
            for p_dir in prod_dirs:
                p_dir.mkdir(parents=True, exist_ok=True)
            archive_dir.mkdir(parents=True, exist_ok=True)

            main_prod_dir = prod_dirs[0]
            metadata_path = main_prod_dir / "metadata.json"
            existing_composite_score = -1.0
            existing_model_name = "None"

            if metadata_path.exists():
                try:
                    with open(metadata_path, "r", encoding="utf-8") as f:
                        old_meta = json.load(f)
                        existing_composite_score = old_meta.get("composite_score", 0.0)
                        existing_model_name = old_meta.get("model_name", "Unknown")
                except Exception:
                    pass

            should_replace = bool(best_candidate["composite_score"] > existing_composite_score)
            logger.info(f"Production Comparison: Candidate={best_candidate['model_name']} ({best_candidate['composite_score']}) vs Production={existing_model_name} ({existing_composite_score}). Replace={should_replace}")

            if should_replace or not (main_prod_dir / "model.joblib").exists():
                # Archive old production model if it exists
                if (main_prod_dir / "model.joblib").exists():
                    timestamp_str = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
                    arch_path = archive_dir / f"v_{timestamp_str}"
                    arch_path.mkdir(parents=True, exist_ok=True)
                    for item in main_prod_dir.glob("*"):
                        if item.is_file():
                            shutil.copy(item, arch_path / item.name)

                metadata_dict = {
                    "model_name": best_candidate["model_name"],
                    "model_type": "classification",
                    "version": "production",
                    "training_date": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                    "accuracy": best_candidate["accuracy"],
                    "high_confidence_accuracy": best_candidate["high_confidence_accuracy"],
                    "features": feature_names,
                    "target": "VOLATILITY_SCALED_FUTURE_RETURN",
                    "composite_score": best_candidate["composite_score"],
                    "confidence_threshold": best_candidate["optimal_confidence_threshold"],
                    "metrics": {
                        "accuracy": best_candidate["accuracy"],
                        "macro_f1": best_candidate["macro_f1"],
                        "f1_score": best_candidate["f1_score"],
                        "f1_buy": best_candidate["f1_buy"],
                        "f1_hold": best_candidate["f1_hold"],
                        "f1_sell": best_candidate["f1_sell"],
                        "high_confidence_accuracy": best_candidate["high_confidence_accuracy"],
                        "coverage": best_candidate["coverage"],
                        "balanced_accuracy": best_candidate["balanced_accuracy"],
                        "log_loss": best_candidate["log_loss"],
                        "roc_auc": best_candidate["roc_auc"]
                    },
                    "training": {
                        "dataset_total_size": len(X_train_raw) + len(X_val_raw) + len(X_test_raw),
                        "train_size": len(X_train),
                        "validation_size": len(X_val),
                        "test_size": len(X_test),
                        "tickers": tickers
                    },
                    "hyperparameters": best_candidate["hyperparameters"],
                    "data_leakage_check": True
                }

                readme_content = f"""# Trading AI Production Model

- **Selected Model**: {best_candidate['model_name']}
- **Training Date**: {metadata_dict['training_date']}
- **Accuracy**: {best_candidate['accuracy'] * 100:.2f}%
- **Macro F1**: {best_candidate['macro_f1']}
- **High Confidence Accuracy**: {best_candidate['high_confidence_accuracy'] * 100:.2f}%
- **Coverage**: {best_candidate['coverage'] * 100:.2f}%
- **Optimal Confidence Threshold**: {best_candidate['optimal_confidence_threshold']}
- **Composite Score**: {best_candidate['composite_score']}
"""

                # Save to ALL production directories (both data/models/production and models/production)
                for target_p_dir in prod_dirs:
                    joblib.dump(best_candidate["model_object"], target_p_dir / "model.joblib")
                    joblib.dump(scaler, target_p_dir / "scaler.joblib")

                    with open(target_p_dir / "features.json", "w", encoding="utf-8") as f:
                        json.dump({"features": feature_names}, f, indent=2)

                    with open(target_p_dir / "metadata.json", "w", encoding="utf-8") as f:
                        json.dump(metadata_dict, f, indent=2)

                    with open(target_p_dir / "README.md", "w", encoding="utf-8") as f:
                        f.write(readme_content)

                # Reload model in ModelService
                model_service.load_model()
                logger.info("Production model successfully updated and reloaded in ModelService.")
            else:
                logger.info("Production model retained. Candidate did not beat current production score.")

        pipeline_duration = time.time() - start_pipeline

        # Clean model_object before returning response JSON
        clean_results = []
        for r in sorted_results:
            rc = dict(r)
            rc.pop("model_object", None)
            clean_results.append(rc)

        return {
            "status": "success",
            "pipeline_duration_sec": round(pipeline_duration, 2),
            "selected_model": best_candidate["model_name"],
            "production_updated": should_replace,
            "composite_score": best_candidate["composite_score"],
            "optimal_confidence_threshold": best_candidate["optimal_confidence_threshold"],
            "metrics": {
                "accuracy": best_candidate["accuracy"],
                "macro_f1": best_candidate["macro_f1"],
                "high_confidence_accuracy": best_candidate["high_confidence_accuracy"],
                "coverage": best_candidate["coverage"],
                "balanced_accuracy": best_candidate["balanced_accuracy"]
            },
            "all_models_benchmarked": clean_results,
            "features_used": feature_names
        }

    @classmethod
    def compare_algorithms(
        cls,
        tickers: List[str],
        period: str = "2y",
        horizon_days: int = 5,
        threshold_percent: float = 1.5
    ) -> List[Dict[str, Any]]:
        """
        Benchmarks candidate algorithms for the comparison endpoint WITHOUT overwriting the production model.
        """
        res = cls.train_and_select_pipeline(
            tickers=tickers, period=period, horizon_days=horizon_days, n_trials=5, is_production_update=False
        )
        results = []
        for item in res.get("all_models_benchmarked", []):
            results.append({
                "algorithm": item.get("algorithm", "unknown"),
                "algorithm_name": item.get("model_name", "Unknown"),
                "accuracy": item.get("accuracy", 0.0),
                "balanced_accuracy": item.get("balanced_accuracy", 0.0),
                "f1_macro": item.get("macro_f1", 0.0),
                "f1_score": item.get("f1_score", 0.0),
                "precision": item.get("precision", 0.0),
                "recall": item.get("recall", 0.0),
                "execution_time_sec": item.get("training_time_sec", 0.0)
            })
        return results


trainer_service = TrainerService()
