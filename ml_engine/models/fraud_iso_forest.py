import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_curve, auc
from typing import Dict, List, Tuple, Union, Any


def train_fraud_anomaly_model(
    df_fraud_features: pd.DataFrame,
    feature_cols: List[str],
    target_col: str = 'is_fraud',
    contamination_rate: float = 0.02,
    model_save_path: str = 'ml_engine/saved_models/fraud_iso_forest.joblib'
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    print("[INFO] Initiating Isolation Forest Fraud Anomaly Model Training...")
    
    X = df_fraud_features[feature_cols].copy()
    y_true = df_fraud_features[target_col].values if target_col in df_fraud_features.columns else None
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    iso_forest = IsolationForest(
        n_estimators=150,
        contamination=contamination_rate,
        max_samples='auto',
        random_state=42,
        n_jobs=-1
    )
    iso_forest.fit(X_scaled)
    
    raw_scores = iso_forest.score_samples(X_scaled)
    offset_scores = -raw_scores
    min_score, max_score = float(offset_scores.min()), float(offset_scores.max())
    score_range = max_score - min_score if max_score > min_score else 1.0
    
    anomaly_scores = (offset_scores - min_score) / score_range
    
    threshold = float(np.percentile(anomaly_scores, 100 * (1 - contamination_rate)))
    y_pred_binary = (anomaly_scores >= threshold).astype(int)
    
    metrics = {}
    if y_true is not None:
        precision_vals, recall_vals, _ = precision_recall_curve(y_true, anomaly_scores)
        pr_auc = float(auc(recall_vals, precision_vals))
        cm = confusion_matrix(y_true, y_pred_binary).tolist()
        
        metrics = {
            "pr_auc": round(pr_auc, 4),
            "confusion_matrix": cm,
            "detected_anomalies": int(np.sum(y_pred_binary)),
            "true_frauds": int(np.sum(y_true)),
            "min_score": round(min_score, 4),
            "max_score": round(max_score, 4)
        }
        print(f"[SUCCESS] Fraud Model Trained. PR-AUC: {metrics['pr_auc']} | Detected Anomalies: {metrics['detected_anomalies']} / {len(y_true)}")
        
    artifact = {
        "model": iso_forest,
        "scaler": scaler,
        "feature_cols": feature_cols,
        "contamination_rate": contamination_rate,
        "anomaly_threshold": round(threshold, 4),
        "min_score": min_score,
        "score_range": score_range,
        "metrics": metrics
    }
    
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    joblib.dump(artifact, model_save_path)
    print(f"[SUCCESS] Serialized Fraud Anomaly Artifact saved to {model_save_path}")
    
    return artifact, metrics


def load_fraud_anomaly_model(model_save_path: str = 'ml_engine/saved_models/fraud_iso_forest.joblib') -> Dict[str, Any]:
    if not os.path.exists(model_save_path):
        raise FileNotFoundError(f"Fraud model artifact not found at {model_save_path}. Please train model first.")
    return joblib.load(model_save_path)



def predict_fraud_risk(
    input_features: Dict[str, float],
    model_artifact: Dict[str, Any] = None,
    model_path: str = 'ml_engine/saved_models/fraud_iso_forest.joblib'
) -> Dict[str, Any]:
    if model_artifact is None:
        model_artifact = load_fraud_anomaly_model(model_path)
        
    model = model_artifact['model']
    scaler = model_artifact['scaler']
    feature_cols = model_artifact['feature_cols']
    threshold = model_artifact.get('anomaly_threshold', 0.65)
    min_score = model_artifact.get('min_score', 0.35)
    score_range = model_artifact.get('score_range', 0.50)
    
    input_df = pd.DataFrame([input_features])[feature_cols]
    input_scaled = scaler.transform(input_df)
    
    raw_score = float(model.score_samples(input_scaled)[0])
    offset = -raw_score
    anomaly_score = round(float(np.clip((offset - min_score) / score_range, 0.0, 1.0)), 4)
    
    is_fraud = bool(anomaly_score >= threshold)
    
    if anomaly_score >= threshold:
        risk_level = 'HIGH'
    elif anomaly_score >= (threshold * 0.7):
        risk_level = 'MEDIUM'
    else:
        risk_level = 'LOW'
        
    risk_factors = []
    if input_features.get('is_impossible_travel', 0) == 1:
        risk_factors.append("IMPOSSIBLE_TRAVEL_SPEED")
    if input_features.get('velocity_spike_ratio', 0.0) >= 3.0:
        risk_factors.append("VELOCITY_SPIKE_DETECTED")
    if input_features.get('amount_z_score', 0.0) >= 2.5:
        risk_factors.append("HIGH_AMOUNT_OUTLIER")
    if input_features.get('category_risk_score', 0.0) >= 0.70:
        risk_factors.append("HIGH_RISK_MERCHANT_CATEGORY")
        
    return {
        "is_fraud": is_fraud,
        "anomaly_score": anomaly_score,
        "risk_level": risk_level,
        "threshold_used": threshold,
        "risk_factors": risk_factors if risk_factors else ["NORMAL_PATTERN"]
    }
