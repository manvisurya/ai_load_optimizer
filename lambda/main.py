
import os
import json
from ingestion import fetch_and_store_metrics
from predictor import predict_future_cpu
from scaler import apply_scaling
from utils import log

def lambda_handler(event, context):
    log("Lambda triggered - starting optimizer run")
    # Step 1: fetch CloudWatch metrics and persist them
    success = fetch_and_store_metrics()
    if not success:
        log("No metrics ingested; exiting")
        return {"status": "no-data"}

    # Step 2: load recent points from DynamoDB & predict
    predicted = predict_future_cpu()
    if predicted is None:
        log("Prediction failed or insufficient data")
        return {"status": "no-prediction"}

    log(f"Predicted CPU: {predicted:.2f}%")

    # Step 3: apply scaling action
    result = apply_scaling(predicted)
    return {"status": "ok", "predicted_cpu": predicted, "scaling_action": result}
