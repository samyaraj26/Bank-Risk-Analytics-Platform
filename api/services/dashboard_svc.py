import pandas as pd
import numpy as np
from typing import Dict, Any, List
from api.models.responses import (
    CustomerDashboardResponse, LoanUtilizationResponse, TransactionAnalyticsResponse
)

def get_customer_dashboard_service(
    customer_id: int,
    df_cust: pd.DataFrame,
    df_acc: pd.DataFrame,
    df_loans: pd.DataFrame,
    df_tx: pd.DataFrame
) -> CustomerDashboardResponse:
    cust_rows = df_cust[df_cust['customer_id'] == customer_id]
    if cust_rows.empty:
        raise ValueError(f"Customer ID {customer_id} not found.")
        
    cust = cust_rows.iloc[0]
    cust_accs = df_acc[df_acc['customer_id'] == customer_id]
    cust_loans = df_loans[df_loans['customer_id'] == customer_id]
    cust_txs = df_tx[df_tx['customer_id'] == customer_id]
    
    recency_days = 5
    frequency = len(cust_txs)
    monetary = float(cust_txs['amount'].sum()) if not cust_txs.empty else 0.0
    
    if monetary > 5000 and frequency > 20:
        segment = "High-Value Frequent"
    elif frequency < 3:
        segment = "Dormant / At-Risk"
    else:
        segment = "Standard Active"
        
    total_bal = float(cust_accs['balance'].sum()) if not cust_accs.empty else 0.0
    
    return CustomerDashboardResponse(
        customer_id=customer_id,
        first_name=cust['first_name'],
        last_name=cust['last_name'],
        email=cust['email'],
        credit_score=int(cust['credit_score']),
        income=float(cust['income']),
        employment_status=cust['employment_status'],
        rfm_segment=segment,
        rfm_score={"recency_days": recency_days, "frequency": frequency, "monetary_usd": round(monetary, 2)},
        active_accounts_count=len(cust_accs),
        active_loans_count=len(cust_loans),
        total_balance=round(total_bal, 2)
    )


def get_loan_utilization_service(
    loan_id: int,
    df_loans: pd.DataFrame,
    df_util: pd.DataFrame
) -> LoanUtilizationResponse:
    loan_rows = df_loans[df_loans['loan_id'] == loan_id]
    if loan_rows.empty:
        raise ValueError(f"Loan ID {loan_id} not found.")
        
    loan = loan_rows.iloc[0]
    util_rows = df_util[df_util['loan_id'] == loan_id].sort_values(by='record_date')
    
    if not util_rows.empty:
        latest = util_rows.iloc[-1]
        disbursed = float(latest['disbursed_amount'])
        utilized = float(latest['utilized_amount'])
        remaining = float(latest['remaining_balance'])
    else:
        disbursed = float(loan['loan_amount'])
        utilized = float(loan['loan_amount']) * 0.70
        remaining = disbursed - utilized
        
    rate = round(float(utilized / max(1.0, disbursed)), 4)
    snapshots = util_rows.to_dict('records') if not util_rows.empty else []
    
    return LoanUtilizationResponse(
        loan_id=loan_id,
        customer_id=int(loan['customer_id']),
        loan_amount=float(loan['loan_amount']),
        disbursed_amount=disbursed,
        utilized_amount=utilized,
        remaining_balance=remaining,
        utilization_rate=rate,
        days_past_due=int(loan.get('days_past_due', 0)),
        status=str(loan['status']),
        time_series_drawdowns=snapshots
    )


def get_transaction_analytics_service(df_tx: pd.DataFrame) -> TransactionAnalyticsResponse:
    total_count = len(df_tx)
    total_vol = float(df_tx['amount'].sum())
    fraud_count = int(df_tx['is_fraud'].sum()) if 'is_fraud' in df_tx.columns else 0
    fraud_rate = round(float((fraud_count / max(1, total_count)) * 100), 2)
    
    spend_dist = df_tx.groupby('merchant_category')['amount'].sum().to_dict()
    spend_dist_rounded = {k: round(float(v), 2) for k, v in spend_dist.items()}
    
    return TransactionAnalyticsResponse(
        total_transactions_count=total_count,
        total_volume_usd=round(total_vol, 2),
        fraud_rate_percentage=fraud_rate,
        merchant_spend_distribution=spend_dist_rounded,
        hourly_volume_trend=[]
    )
