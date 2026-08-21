import pandas as pd
import os
from fastapi import APIRouter, HTTPException
from api.models.responses import LoanUtilizationResponse
from api.services.dashboard_svc import get_loan_utilization_service

router = APIRouter(prefix="/loan", tags=["Loan Dashboard"])

@router.get("/{loan_id}/utilization", response_model=LoanUtilizationResponse)
def get_loan_utilization(loan_id: int):
    raw_dir = "data/raw"
    try:
        df_loans = pd.read_csv(os.path.join(raw_dir, "loans.csv"))
        df_util = pd.read_csv(os.path.join(raw_dir, "loan_utilization.csv"))
        return get_loan_utilization_service(loan_id, df_loans, df_util)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading loan utilization data: {e}")
