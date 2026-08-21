from pydantic import BaseModel, Field
from typing import Optional

class CreditPredictionRequest(BaseModel):
    customer_id: int = Field(..., gt=0, description="Unique customer ID")
    income: float = Field(..., gt=0, description="Annual gross income in USD")
    loan_amount: float = Field(..., gt=0, description="Requested principal loan amount")
    interest_rate: float = Field(..., ge=0.0, le=100.0, description="Annual percentage rate APR (%)")
    term_months: int = Field(..., gt=0, description="Loan term duration in months")
    monthly_payment: float = Field(..., ge=0.0, description="Calculated monthly repayment amount")
    credit_score: int = Field(..., ge=300, le=850, description="FICO Credit score (300 to 850)")
    employment_status: str = Field(..., description="Employment status (EMPLOYED, SELF_EMPLOYED, RETIRED, UNEMPLOYED)")
    employment_length_years: int = Field(0, ge=0, description="Years at current employer")
    days_past_due: int = Field(0, ge=0, description="Current Days Past Due (DPD) delinquency count")


class FraudPredictionRequest(BaseModel):
    transaction_id: int = Field(..., gt=0, description="Unique transaction ID")
    account_id: int = Field(..., gt=0, description="Linked account ID")
    customer_id: int = Field(..., gt=0, description="Linked customer ID")
    amount: float = Field(..., gt=0, description="Transaction monetary amount ($)")
    transaction_type: str = Field("DEBIT", description="Transaction classification (DEBIT, CREDIT, TRANSFER)")
    merchant_category: str = Field(..., description="Merchant category (Grocery, Tech, Travel, Luxury, etc.)")
    merchant_sub_category: Optional[str] = Field(None, description="Detailed sub-category")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Transaction GPS latitude")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Transaction GPS longitude")


class DashboardFilterRequest(BaseModel):
    customer_id: Optional[int] = Field(None, description="Optional customer ID filter")
    time_window_days: int = Field(30, ge=1, le=365, description="Rolling time window in days")
