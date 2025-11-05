
import os
import boto3
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from utils import log
from datetime import datetime, timedelta

REGION = os.environ.get("AWS_REGION", "eu-central-1")
DDB_TABLE = os.environ.get("DDB_TABLE")
PRED_AHEAD_MIN = int(os.environ.get("PREDICT_AHEAD_MIN", "5"))

dynamodb = boto3.resource("dynamodb", region_name=REGION)
table = dynamodb.Table(DDB_TABLE)  # type: ignore

def load_recent_points(minutes=30):
    # For simplicity scan and filter last N minutes; for production use Query with sort key range
    now = datetime.utcnow()
    window_start = (now - timedelta(minutes=minutes)).isoformat()
    resp = table.scan()
    items = resp.get("Items", [])
    rows = []
    for it in items:
        ts = it.get("ts_iso")
        if ts and ts >= window_start:
            try:
                cpu = float(it.get("cpu", 0.0))
                rows.append({"ts": ts, "cpu": cpu})
            except:
                continue
    if not rows:
        return None
    df = pd.DataFrame(rows)
    df = df.sort_values("ts")
    return df

def predict_future_cpu():
    df = load_recent_points()
    if df is None or df.empty:
        log("No recent points for prediction")
        return None

    df = df.reset_index(drop=True)
    df["idx"] = np.arange(len(df))
    X = df[["idx"]].values
    y = df["cpu"].values

    if len(X) < 3:
        log("Insufficient points for regression")
        return None

    model = LinearRegression()
    y_np = np.asarray(y)
    model.fit(X, y_np)  # Convert to numpy array
    future_index = np.array([[len(X) + PRED_AHEAD_MIN]])
    pred = model.predict(future_index)[0]
    return float(pred)
