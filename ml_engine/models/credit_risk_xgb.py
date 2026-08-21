import os
import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, precision_recall_curve, auc, classification_report, confusion_matrix
from typing import Dict, List, Tuple, Union, Any


def evaluate_credit_model_performance(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
    roc_auc = float(roc_auc_score(y_true, y_prob))
    precision_vals, recall_vals, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = float(auc(recall_vals, precision_vals))
    cm = confusion_matrix(y_true, y_pred).tolist()
    
    return {
        "roc_auc": round(roc_auc, 4),
        "pr_auc": round(pr_auc, 4),
        "confusion_matrix": cm,
        "true_negatives": cm[0][0],
        "false_positives": cm[0][1],
        "false_negatives": cm[1][0],
        "true_positives": cm[1][1]
    }



def train_credit_risk_model(
    df_features: pd.DataFrame,
    feature_cols: List[str],
    target_col: str = 'target_default',
    model_save_path: str = 'ml_engine/saved_models/credit_risk_xgb.joblib'
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    print("[INFO] Initiating XGBoost Credit Risk Model Training...")
    
    X = df_features[feature_cols]
    y = df_features[target_col].values
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    
    num_neg = np.sum(y_train == 0)
    num_pos = np.sum(y_train == 1)
    scale_weight = float(num_neg / max(1, num_pos))
    
    model = xgb.XGBClassifier(
        n_estimators=150,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_weight,
        eval_metric='logloss',
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob >= 0.35).astype(int) 
    
    metrics = evaluate_credit_model_performance(y_test, y_pred, y_prob)
    print(f"[SUCCESS] Model Trained. ROC-AUC: {metrics['roc_auc']} | PR-AUC: {metrics['pr_auc']}")
    
    
    explainer = shap.TreeExplainer(model)
    
    importances = dict(zip(feature_cols, [round(float(v), 4) for v in model.feature_importances_]))
    sorted_importances = dict(sorted(importances.items(), key=lambda x: x[1], reverse=True))
    
    artifact = {
        "model": model,
        "explainer": explainer,
        "feature_cols": feature_cols,
        "decision_threshold": 0.35,
        "feature_importances": sorted_importances,
        "metrics": metrics
    }
    
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    joblib.dump(artifact, model_save_path)
    print(f"[SUCCESS] Serialized Credit Model Artifact saved to {model_save_path}")
    
    return artifact, metrics



def load_credit_risk_model(model_save_path: str = 'ml_engine/saved_models/credit_risk_xgb.joblib') -> Dict[str, Any]:
    if not os.path.exists(model_save_path):
        raise FileNotFoundError(f"Credit risk model artifact not found at {model_save_path}. Please train model first.")
    return joblib.load(model_save_path)


def predict_credit_risk(
    input_features: Dict[str, float],
    model_artifact: Dict[str, Any] = None,
    model_path: str = 'ml_engine/saved_models/credit_risk_xgb.joblib'
) -> Dict[str, Any]:
    if model_artifact is None:
        model_artifact = load_credit_risk_model(model_path)
        
    model = model_artifact['model']
    explainer = model_artifact['explainer']
    feature_cols = model_artifact['feature_cols']
    threshold = model_artifact.get('decision_threshold', 0.35)
    
    input_df = pd.DataFrame([input_features])[feature_cols]
    
    pod_score = float(model.predict_proba(input_df)[0, 1])
    decision = 'REJECTED' if pod_score >= threshold else 'APPROVED'
    
    shap_values = explainer.shap_values(input_df)[0]
    shap_explanation = {}
    for col, val in zip(feature_cols, shap_values):
        shap_explanation[col] = round(float(val), 4)
        
    sorted_shap = dict(sorted(shap_explanation.items(), key=lambda x: abs(x[1]), reverse=True))
    
    return {
        "probability_of_default": round(pod_score, 4),
        "decision": decision,
        "threshold_used": threshold,
        "shap_explanation": sorted_shap,
        "top_rejection_reasons": [k for k, v in sorted_shap.items() if v > 0][:3]
    }
