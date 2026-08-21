import os
from typing import Dict, Any, Generator
from fastapi import Request, HTTPException

def get_credit_model_dependency(request: Request) -> Dict[str, Any]:
    model = getattr(request.app.state, 'credit_model', None)
    if model is None:
        raise HTTPException(
            status_code=500, 
            detail="Credit ML model artifact is not loaded in server memory."
        )
    return model

def get_fraud_model_dependency(request: Request) -> Dict[str, Any]:
    model = getattr(request.app.state, 'fraud_model', None)
    if model is None:
        raise HTTPException(
            status_code=500, 
            detail="Fraud ML model artifact is not loaded in server memory."
        )
    return model

def get_db_session() -> Generator:
    db = None
    try:
        yield db
    finally:
        if db:
            db.close()
