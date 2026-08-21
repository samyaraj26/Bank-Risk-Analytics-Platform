import pandas as pd
import os
from fastapi import APIRouter, HTTPException
from api.models.responses import CustomerDashboardResponse
from api.services.dashboard_svc import get_customer_dashboard_service

router = APIRouter(prefix="/customer", tags=["Customer Dashboard"])

@router.get("/{customer_id}", response_model=CustomerDashboardResponse)
def get_customer_dashboard(customer_id: int):
    raw_dir = "data/raw"
    try:
        df_cust = pd.read_csv(os.path.join(raw_dir, "customers.csv"))
        df_acc = pd.read_csv(os.path.join(raw_dir, "accounts.csv"))
        df_loans = pd.read_csv(os.path.join(raw_dir, "loans.csv"))
        df_tx = pd.read_csv(os.path.join(raw_dir, "transactions.csv"))
        return get_customer_dashboard_service(customer_id, df_cust, df_acc, df_loans, df_tx)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading dashboard data: {e}")
