
import os
import boto3
from utils import log

REGION = os.environ.get("AWS_REGION", "eu-central-1")
ASG_NAME = os.environ.get("ASG_NAME")
SCALE_UP_THRESHOLD = float(os.environ.get("SCALE_UP_THRESHOLD", "70"))
SCALE_DOWN_THRESHOLD = float(os.environ.get("SCALE_DOWN_THRESHOLD", "30"))

autoscaling = boto3.client("autoscaling", region_name=REGION)

def apply_scaling(predicted_cpu):
    try:
        asg = autoscaling.describe_auto_scaling_groups(AutoScalingGroupNames=[ASG_NAME])["AutoScalingGroups"][0]
    except Exception as e:
        log(f"Error retrieving ASG info: {e}")
        return {"error": str(e)}

    desired = asg.get("DesiredCapacity")
    min_size = asg.get("MinSize")
    max_size = asg.get("MaxSize")

    action = "none"
    new_desired = desired

    if predicted_cpu > SCALE_UP_THRESHOLD:
        # scale up by 1, bounded
        new_desired = min(max_size, desired + 1)
        if new_desired > desired:
            action = "scale_up"
    elif predicted_cpu < SCALE_DOWN_THRESHOLD and desired > min_size:
        new_desired = max(min_size, desired - 1)
        if new_desired < desired:
            action = "scale_down"

    if action != "none" and new_desired != desired:
        autoscaling.set_desired_capacity(
            AutoScalingGroupName=ASG_NAME,
            DesiredCapacity=new_desired,
            HonorCooldown=False
        )
        log(f"ASG {ASG_NAME} desired capacity changed {desired} -> {new_desired}")
        return {"action": action, "previous": desired, "new": new_desired}
    else:
        log(f"No scaling action required. ASG desired={desired}")
        return {"action": "none", "desired": desired}
