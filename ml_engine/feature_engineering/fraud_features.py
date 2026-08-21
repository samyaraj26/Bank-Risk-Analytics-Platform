import numpy as np
import pandas as pd
import math
from typing import Dict, List, Tuple, Union


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 4)


def calculate_travel_speed(distance_km: float, time_delta_seconds: float) -> float:
    if time_delta_seconds <= 0:
        return 0.0
    hours = time_delta_seconds / 3600.0
    return round(float(distance_km / hours), 2)


def calculate_amount_z_score(amount: float, mean_amount: float, std_amount: float) -> float:
    std_val = std_amount if std_amount > 0 else 1.0
    return round(float((amount - mean_amount) / std_val), 4)


def get_merchant_category_risk(category: str) -> float:
    category_weights = {
        'Luxury': 0.85,
        'Tech': 0.70,
        'Travel': 0.65,
        'Entertainment': 0.40,
        'Utilities': 0.15,
        'Grocery': 0.10,
        'Healthcare': 0.10
    }
    return category_weights.get(str(category).capitalize(), 0.30)



def build_fraud_feature_matrix(df_transactions: pd.DataFrame) -> pd.DataFrame:
    print("[INFO] Building Fraud Feature Matrix for Isolation Forest & XGBoost...")
    
    df = df_transactions.copy()
    df['created_at'] = pd.to_datetime(df['created_at'])
    df = df.sort_values(by=['customer_id', 'created_at']).reset_index(drop=True)
    
    features_list = []
    
    for customer_id, group in df.groupby('customer_id'):
        cust_txs = group.to_dict('records')
        n = len(cust_txs)
        
        amounts = [t['amount'] for t in cust_txs]
        mean_30d = np.mean(amounts)
        std_30d = np.std(amounts)
        
        for i in range(n):
            curr = cust_txs[i]
            curr_time = curr['created_at']
            curr_amount = float(curr['amount'])
            
            v1h = sum(1 for j in range(i) if (curr_time - cust_txs[j]['created_at']).total_seconds() <= 3600)
            v12h = sum(1 for j in range(i) if (curr_time - cust_txs[j]['created_at']).total_seconds() <= 43200)
            v24h = sum(1 for j in range(i) if (curr_time - cust_txs[j]['created_at']).total_seconds() <= 86400)
            
            v_spike = round(float(v1h / ((v24h / 24.0) + 1.0)), 4)
            
            if i > 0:
                prev = cust_txs[i - 1]
                dist_km = haversine_distance(
                    float(prev['latitude']), float(prev['longitude']),
                    float(curr['latitude']), float(curr['longitude'])
                )
                time_delta = (curr_time - prev['created_at']).total_seconds()
                speed = calculate_travel_speed(dist_km, time_delta)
            else:
                dist_km = 0.0
                time_delta = 0.0
                speed = 0.0
                
            impossible_travel = 1 if speed > 800.0 else 0
            
            z_score = calculate_amount_z_score(curr_amount, mean_30d, std_30d)
            amount_ratio = round(float(curr_amount / (mean_30d + 1.0)), 4)
            
            cat_risk = get_merchant_category_risk(curr['merchant_category'])
            
            features_list.append({
                'transaction_id': curr['transaction_id'],
                'customer_id': customer_id,
                'amount': curr_amount,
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
                'category_risk_score': cat_risk,
                'is_fraud': 1 if curr.get('is_fraud', False) else 0
            })
            
    df_fraud_features = pd.DataFrame(features_list)
    print(f"[SUCCESS] Extracted {len(df_fraud_features)} fraud feature vectors across {len(df_fraud_features.columns) - 3} features.")
    return df_fraud_features


def get_fraud_feature_names() -> List[str]:
    return [
        'amount',
        'velocity_1h',
        'velocity_12h',
        'velocity_24h',
        'velocity_spike_ratio',
        'haversine_distance_km',
        'time_delta_seconds',
        'travel_speed_kmh',
        'is_impossible_travel',
        'amount_z_score',
        'amount_ratio_to_avg',
        'category_risk_score'
    ]
