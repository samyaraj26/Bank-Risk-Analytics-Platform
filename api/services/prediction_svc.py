import numpy as np
import pandas as pd
from typing import Dict, Any, List
from api.models.requests import CreditPredictionRequest, FraudPredictionRequest
from api.models.responses import CreditPredictionResponse, FraudPredictionResponse
from ml_engine.feature_engineering.credit_features import (
    calculate_dti, calculate_lti, calculate_pti, 
    calculate_credit_utilization, extract_delinquency_features, calculate_employment_stability
)
from ml_engine.feature_engineering.fraud_features import (
    haversine_distance, calculate_travel_speed, calculate_amount_z_score, get_merchant_category_risk
)
from ml_engine.models.credit_risk_xgb import predict_credit_risk
from ml_engine.models.fraud_iso_forest import predict_fraud_risk


def run_credit_prediction_service(
    request: CreditPredictionRequest,
    model_artifact: Dict[str, Any]
) -> CreditPredictionResponse:
    dti = calculate_dti(request.monthly_payment, 400.0, request.income)
    lti = calculate_lti(request.loan_amount, request.income)
    pti = calculate_pti(request.monthly_payment, request.income)
    utilization = 0.25
    delinq = extract_delinquency_features(request.days_past_due)
    emp_stability = calculate_employment_stability(request.employment_status, request.employment_length_years)
    
    feature_dict = {
        'dti_ratio': dti,
        'lti_ratio': lti,
        'pti_ratio': pti,
        'credit_utilization': utilization,
        'credit_score': request.credit_score,
        'credit_risk_index': round(1.0 - ((request.credit_score - 300) / 550.0), 4),
        'income': request.income,
        'employment_length_years': request.employment_length_years,
        'employment_stability': emp_stability,
        'loan_amount': request.loan_amount,
        'interest_rate': request.interest_rate,
        'term_months': request.term_months,
        'has_30dpd_plus': delinq['has_30dpd_plus'],
        'has_90dpd_plus': delinq['has_90dpd_plus'],
        'delinquency_severity': delinq['delinquency_severity']
    }
    
    result = predict_credit_risk(feature_dict, model_artifact)
    pod = result['probability_of_default']
    
    return CreditPredictionResponse(
        customer_id=request.customer_id,
        probability_of_default=pod,
        probability_percentage=f"{pod * 100:.2f}%",
        decision=result['decision'],
        threshold_used=result['threshold_used'],
        dti_ratio=dti,
        lti_ratio=lti,
        pti_ratio=pti,
        credit_utilization=utilization,
        shap_explanation=result['shap_explanation'],
        top_rejection_reasons=result['top_rejection_reasons']
    )


def run_fraud_prediction_service(
    request: FraudPredictionRequest,
    model_artifact: Dict[str, Any],
    recent_txs: List[Dict[str, Any]] = None
) -> FraudPredictionResponse:
    if recent_txs and len(recent_txs) > 0:
        prev_tx = recent_txs[-1]
        dist_km = haversine_distance(
            float(prev_tx['latitude']), float(prev_tx['longitude']),
            request.latitude, request.longitude
        )
        time_delta = 300.0
        speed = calculate_travel_speed(dist_km, time_delta)
        v1h = len(recent_txs)
        v12h = len(recent_txs)
        v24h = len(recent_txs)
        mean_30d = np.mean([t['amount'] for t in recent_txs])
        std_30d = np.std([t['amount'] for t in recent_txs])
    else:
        dist_km = 0.0
        time_delta = 0.0
        speed = 0.0
        v1h = 1
        v12h = 1
        v24h = 1
        mean_30d = request.amount
        std_30d = 1.0
        
    v_spike = round(float(v1h / ((v24h / 24.0) + 1.0)), 4)
    impossible_travel = 1 if speed > 800.0 else 0
    z_score = calculate_amount_z_score(request.amount, mean_30d, std_30d)
    amount_ratio = round(float(request.amount / (mean_30d + 1.0)), 4)
    cat_risk = get_merchant_category_risk(request.merchant_category)
    
    feature_dict = {
        'amount': request.amount,
        'velocity_1h': v1h,
        'velocity_12h': v12h,
        'velocity_24h': v24h,
        'velocity_spike_ratio': v_spike,
        'haversine_distance_km': dist_km,
        'time_delta_seconds': time_delta,
        'travel_speed_kmh': speed,
        'is_impossible_travel': impossible_travel,
        'amount_z_score': z_score,
        'amount_ratio_to_avg': amount_ratio,
        'category_risk_score': cat_risk
    }
    
    result = predict_fraud_risk(feature_dict, model_artifact)
    
    return FraudPredictionResponse(
        transaction_id=request.transaction_id,
        customer_id=request.customer_id,
        is_fraud=result['is_fraud'],
        anomaly_score=result['anomaly_score'],
        risk_level=result['risk_level'],
        threshold_used=result['threshold_used'],
        risk_factors=result['risk_factors']
    )
