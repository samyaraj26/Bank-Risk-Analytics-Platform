from fastapi import APIRouter, Request, HTTPException
from api.models.requests import FraudPredictionRequest
from api.models.responses import FraudPredictionResponse
from api.services.prediction_svc import run_fraud_prediction_service

router = APIRouter(prefix="/predict", tags=["ML Predictions"])

@router.post("/fraud", response_model=FraudPredictionResponse)
def predict_fraud(request: FraudPredictionRequest, req: Request):
    model_artifact = getattr(req.app.state, 'fraud_model', None)
    if not model_artifact:
        raise HTTPException(status_code=500, detail="Fraud ML model artifact not loaded.")
    return run_fraud_prediction_service(request, model_artifact)
