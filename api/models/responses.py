from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any

class CreditPredictionResponse(BaseModel):
    customer_id: int
    probability_of_default: float = Field(..., ge=0.0, le=1.0, description="PoD score between 0.0 and 1.0")
    probability_percentage: str = Field(..., description="Formatted PoD percentage (e.g. '15.24%')")
    decision: str = Field(..., description="Underwriting decision (APPROVED or REJECTED)")
    threshold_used: float = Field(..., description="Policy decision threshold used")
    dti_ratio: float = Field(..., description="Calculated Debt-to-Income ratio")
    lti_ratio: float = Field(..., description="Calculated Loan-to-Income ratio")
    pti_ratio: float = Field(..., description="Calculated Payment-to-Income ratio")
    credit_utilization: float = Field(..., description="Calculated Revolving Credit Utilization ratio")
    shap_explanation: Dict[str, float] = Field(..., description="Feature attribution impact scores")
    top_rejection_reasons: List[str] = Field(..., description="Primary adverse action drivers")

class FraudPredictionResponse(BaseModel):
    transaction_id: int
    customer_id: int
    is_fraud: bool = Field(..., description="Binary fraud classification flag")
    anomaly_score: float = Field(..., ge=0.0, le=1.0, description="Normalized Isolation Forest score")
    risk_level: str = Field(..., description="Threat categorization (HIGH, MEDIUM, LOW)")
    threshold_used: float = Field(..., description="Anomaly classification threshold")
    risk_factors: List[str] = Field(..., description="Triggered security risk flags")

class CustomerDashboardResponse(BaseModel):
    customer_id: int
    first_name: str
    last_name: str
    email: str
    credit_score: int
    income: float
    employment_status: str
    rfm_segment: str = Field(..., description="Customer tier (High-Value, Dormant, At-Risk)")
    rfm_score: Dict[str, float] = Field(..., description="Recency, Frequency, Monetary values")
    active_accounts_count: int
    active_loans_count: int
    total_balance: float

class LoanUtilizationResponse(BaseModel):
    loan_id: int
    customer_id: int
    loan_amount: float
    disbursed_amount: float
    utilized_amount: float
    remaining_balance: float
    utilization_rate: float = Field(..., description="Percentage of principal utilized")
    days_past_due: int
    status: str
    time_series_drawdowns: List[Dict[str, Any]] = Field(..., description="Historical drawdown snapshots")

class TransactionAnalyticsResponse(BaseModel):
    total_transactions_count: int
    total_volume_usd: float
    fraud_rate_percentage: float
    merchant_spend_distribution: Dict[str, float]
    hourly_volume_trend: List[Dict[str, Any]]
