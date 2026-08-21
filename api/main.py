import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import credit, fraud, customer, loan
from ml_engine.models.credit_risk_xgb import load_credit_risk_model
from ml_engine.models.fraud_iso_forest import load_fraud_anomaly_model

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[INFO] Starting FastAPI Server: Loading ML Model Artifacts into System Memory...")
    
    credit_path = "ml_engine/saved_models/credit_risk_xgb.joblib"
    fraud_path = "ml_engine/saved_models/fraud_iso_forest.joblib"
    
    try:
        if os.path.exists(credit_path):
            app.state.credit_model = load_credit_risk_model(credit_path)
            print("[SUCCESS] Loaded XGBoost Credit Risk Model into RAM.")
        else:
            app.state.credit_model = None
            print("[WARNING] Credit risk model artifact not found.")
            
        if os.path.exists(fraud_path):
            app.state.fraud_model = load_fraud_anomaly_model(fraud_path)
            print("[SUCCESS] Loaded Isolation Forest Fraud Model into RAM.")
        else:
            app.state.fraud_model = None
            print("[WARNING] Fraud model artifact not found.")
            
    except Exception as e:
        print(f"[ERROR] Exception during model pre-loading: {e}")
        
    yield
    print("[INFO] Shutting down FastAPI Server Gateway...")

app = FastAPI(
    title="Bank Risk Analytics Platform API",
    description="Production API Gateway for Credit Risk Underwriting, Fraud Detection & Financial Intelligence",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(credit.router)
app.include_router(fraud.router)
app.include_router(customer.router)
app.include_router(loan.router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "Bank Risk Analytics API Gateway",
        "docs_url": "/docs",
        "health": "OK"
    }
