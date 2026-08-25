#!/usr/bin/env python3
"""
Standalone CLI entrypoint for Machine Learning Model Training & Evaluation.

Usage:
    python train.py
"""

import sys
import json
import logging
from pathlib import Path

# Ensure backend package is in python path
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.logging import logger
from app.services.trainer_service import trainer_service, DEFAULT_TRAINING_TICKERS

def main():
    print("=" * 70)
    print("      TRADING AI - MACHINE LEARNING MODEL TRAINING PIPELINE")
    print("=" * 70)
    print(f"Training Tickers: {DEFAULT_TRAINING_TICKERS}")
    print("Horizon: 5 Days")
    print("Optuna Trials per model: 20")
    print("-" * 70)

    try:
        results = trainer_service.train_and_select_pipeline(
            tickers=DEFAULT_TRAINING_TICKERS,
            period="2y",
            horizon_days=5,
            n_trials=20,
            threshold_param=0.5
        )

        print("\n" + "=" * 70)
        print("                 BENCHMARK RESULTS & SELECTION")
        print("=" * 70)
        print(f"{'Model':<32} | {'Accuracy':<8} | {'Macro F1':<8} | {'HC Acc':<8} | {'Coverage':<8} | {'Score':<6}")
        print("-" * 75)

        for model in results.get("all_models_benchmarked", []):
            m_name = model.get("model_name", "Unknown")[:30]
            acc = f"{model.get('accuracy', 0.0)*100:.1f}%"
            f1 = f"{model.get('macro_f1', 0.0):.3f}"
            hc_acc = f"{model.get('high_confidence_accuracy', 0.0)*100:.1f}%"
            cov = f"{model.get('coverage', 0.0)*100:.1f}%"
            score = f"{model.get('composite_score', 0.0):.3f}"
            print(f"{m_name:<32} | {acc:<8} | {f1:<8} | {hc_acc:<8} | {cov:<8} | {score:<6}")

        print("-" * 75)
        print(f"SELECTED BEST MODEL      : {results.get('selected_model')}")
        print(f"OPTIMAL CONFIDENCE THRESHOLD : {results.get('optimal_confidence_threshold')}")
        print(f"PRODUCTION UPDATED       : {results.get('production_updated')}")
        print(f"TOTAL PIPELINE TIME      : {results.get('pipeline_duration_sec')} seconds")
        print("=" * 70 + "\n")

    except Exception as e:
        logger.error(f"Training pipeline execution failed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
