from fastapi import APIRouter, Request, HTTPException
from api.models.requests import CreditPredictionRequest
from api.models.responses import CreditPredictionResponse
from api.services.prediction_svc import run_credit_prediction_service

router = APIRouter(prefix="/predict", tags=["ML Predictions"])

@router.post("/credit", response_model=CreditPredictionResponse)
def predict_credit(request: CreditPredictionRequest, req: Request):
    model_artifact = getattr(req.app.state, 'credit_model', None)
    if not model_artifact:
        raise HTTPException(status_code=500, detail="Credit ML model artifact not loaded.")
    return run_credit_prediction_service(request, model_artifact)
