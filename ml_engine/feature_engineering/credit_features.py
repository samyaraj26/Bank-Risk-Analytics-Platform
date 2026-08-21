import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Union


def calculate_dti(monthly_payment: float, existing_monthly_debt: float, annual_income: float) -> float:
    if annual_income <= 0:
        return 1.0
    monthly_income = annual_income / 12.0
    total_monthly_debt = max(0.0, monthly_payment) + max(0.0, existing_monthly_debt)
    return round(float(total_monthly_debt / monthly_income), 4)


def calculate_lti(loan_amount: float, annual_income: float) -> float:
    if annual_income <= 0:
        return 10.0
    return round(float(max(0.0, loan_amount) / annual_income), 4)


def calculate_pti(monthly_payment: float, annual_income: float) -> float:
    if annual_income <= 0:
        return 1.0
    monthly_income = annual_income / 12.0
    return round(float(max(0.0, monthly_payment) / monthly_income), 4)


def calculate_credit_utilization(balance: float, credit_limit: float) -> float:
    if credit_limit <= 0:
        return 0.0 if balance <= 0 else 1.0
    return round(float(max(0.0, balance) / credit_limit), 4)


def extract_delinquency_features(days_past_due: int) -> Dict[str, Union[int, float]]:
    dpd = max(0, days_past_due)
    return {
        "has_30dpd_plus": 1 if dpd >= 30 else 0,
        "has_60dpd_plus": 1 if dpd >= 60 else 0,
        "has_90dpd_plus": 1 if dpd >= 90 else 0,
        "delinquency_severity": round(min(1.0, dpd / 180.0), 4)
    }


def calculate_employment_stability(employment_status: str, length_years: int) -> float:
    status_weights = {
        'EMPLOYED': 1.0,
        'SELF_EMPLOYED': 0.85,
        'RETIRED': 0.70,
        'UNEMPLOYED': 0.10
    }
    weight = status_weights.get(str(employment_status).upper(), 0.5)
    tenure_factor = min(1.0, max(0, length_years) / 10.0)
    return round(float(weight * (0.4 + 0.6 * tenure_factor)), 4)


def build_credit_feature_matrix(
    df_customers: pd.DataFrame,
    df_accounts: pd.DataFrame,
    df_loans: pd.DataFrame
) -> pd.DataFrame:
    print("[INFO] Building Credit Feature Matrix for XGBoost training/inference...")
    
    rev_accounts = df_accounts[df_accounts['account_type'] == 'CREDIT_CARD'].groupby('customer_id').agg(
        total_credit_balance=('balance', 'sum'),
        total_credit_limit=('credit_limit', 'sum')
    ).reset_index() if not df_accounts.empty else pd.DataFrame(columns=['customer_id', 'total_credit_balance', 'total_credit_limit'])

    df_merged = df_loans.merge(df_customers, on='customer_id', how='inner')
    df_merged = df_merged.merge(rev_accounts, on='customer_id', how='left')
    
    df_merged['total_credit_balance'] = df_merged['total_credit_balance'].fillna(0.0)
    df_merged['total_credit_limit'] = df_merged['total_credit_limit'].fillna(0.0)
    
    features_list = []
    
    for idx, row in df_merged.iterrows():
        annual_income = float(row['income'])
        loan_amount = float(row['loan_amount'])
        monthly_payment = float(row['monthly_payment'])
        credit_score = int(row['credit_score'])
        dpd = int(row.get('days_past_due', 0))
        
        dti = calculate_dti(monthly_payment, 400.0, annual_income)
        lti = calculate_lti(loan_amount, annual_income)
        pti = calculate_pti(monthly_payment, annual_income)
        
        utilization = calculate_credit_utilization(
            row['total_credit_balance'], 
            row['total_credit_limit']
        )
        
        delinq = extract_delinquency_features(dpd)
        
        emp_stability = calculate_employment_stability(
            row['employment_status'], 
            row.get('employment_length_years', 0)
        )
        
        status_upper = str(row['status']).upper()
        target_default = 1 if status_upper in ['DEFAULTED', 'DELINQUENT'] else 0
        
        features_list.append({
            'loan_id': row['loan_id'],
            'customer_id': row['customer_id'],
            'dti_ratio': dti,
            'lti_ratio': lti,
            'pti_ratio': pti,
            'credit_utilization': utilization,
            'credit_score': credit_score,
            'credit_risk_index': round(1.0 - ((credit_score - 300) / 550.0), 4),
            'income': annual_income,
            'employment_length_years': int(row.get('employment_length_years', 0)),
            'employment_stability': emp_stability,
            'loan_amount': loan_amount,
            'interest_rate': float(row['interest_rate']),
            'term_months': int(row['term_months']),
            'has_30dpd_plus': delinq['has_30dpd_plus'],
            'has_90dpd_plus': delinq['has_90dpd_plus'],
            'delinquency_severity': delinq['delinquency_severity'],
            'target_default': target_default
        })
        
    df_feature_matrix = pd.DataFrame(features_list)
    print(f"[SUCCESS] Extracted {len(df_feature_matrix)} credit feature vectors across {len(df_feature_matrix.columns) - 3} features.")
    return df_feature_matrix


def get_credit_feature_names() -> List[str]:
    return [
        'dti_ratio',
        'lti_ratio',
        'pti_ratio',
        'credit_utilization',
        'credit_score',
        'credit_risk_index',
        'income',
        'employment_length_years',
        'employment_stability',
        'loan_amount',
        'interest_rate',
        'term_months',
        'has_30dpd_plus',
        'has_90dpd_plus',
        'delinquency_severity'
    ]

if __name__ == "__main__":
    print(get_credit_feature_names())
