
import os
from datetime import datetime, timedelta
import boto3
import pandas as pd
from utils import log
from typing import Any

REGION = os.environ.get("AWS_REGION", "eu-central-1")
DDB_TABLE = os.environ.get("DDB_TABLE")

cloudwatch = boto3.client("cloudwatch", region_name=REGION)
dynamodb = boto3.resource("dynamodb", region_name=REGION)
table: Any = dynamodb.Table(DDB_TABLE)  # type: ignore

def fetch_and_store_metrics():
    # Config
    window_min = int(os.environ.get("FETCH_WINDOW_MIN", "30"))
    period = 60
    now = datetime.utcnow()
    start = now - timedelta(minutes=window_min)

    # NOTE: If ASG has many instances you might aggregate by AutoScalingGroupName or use per-instance
    # Here we pull EC2: CPU for the ASG's instances via the metric dimension "AutoScalingGroupName"
    # If your metric aggregation requires per-instance, you can loop instances.
    namespace = "AWS/EC2"
    metric = "CPUUtilization"

    try:
        resp = cloudwatch.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric,
            StartTime=start,
            EndTime=now,
            Period=period,
            Statistics=["Average"],
            # For ASG-level metric you may need another namespace or metric; typically EC2 metrics are per instance.
            # Use Dimensions accordingly. If using per-instance, set InstanceId dimension.
        )
    except Exception as e:
        log(f"Error fetching metrics: {e}")
        return False

    datapoints = resp.get("Datapoints", [])
    if not datapoints:
        log("No datapoints fetched from CloudWatch")
        return False

    # Sort and store as items
    for dp in sorted(datapoints, key=lambda x: x["Timestamp"]):
        ts = dp["Timestamp"].isoformat()
        cpu = float(dp.get("Average", 0.0))
        key = f"cpu#auto"  # metric_key, choose a prefix to indicate metric type / resource
        item = {
            "metric_key": key,
            "ts_iso": ts,
            "cpu": str(cpu)  # store numbers as string or number; dynamodb resource will infer
        }
        try:
            table.put_item(Item=item)
        except Exception as e:
            log(f"Error writing to DynamoDB: {e}")

    log(f"Stored {len(datapoints)} datapoints to DynamoDB")
    return True
