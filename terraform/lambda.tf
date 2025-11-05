data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = var.lambda_src_dir
  output_path = "${path.module}/lambda_package_${random_id.suffix.hex}.zip"
}

resource "aws_s3_object" "lambda_upload" {
  bucket = aws_s3_bucket.artifacts.id
  key    = "lambda_packages/${basename(data.archive_file.lambda_zip.output_path)}"
  source = data.archive_file.lambda_zip.output_path
}

resource "aws_lambda_function" "optimizer" {
  function_name = "${var.project_name}-optimizer"
  role          = aws_iam_role.lambda_role.arn
  handler       = "main.lambda_handler"
  runtime       = "python3.11"
  s3_bucket     = aws_s3_bucket.artifacts.id
  s3_key        = aws_s3_bucket_object.lambda_upload.key
  publish       = true
  timeout       = 120
  memory_size   = 512
  environment {
    variables = {
      DDB_TABLE          = aws_dynamodb_table.metrics.name
      ASG_NAME           = aws_autoscaling_group.app_asg.name
      AWS_REGION         = var.aws_region
      FETCH_WINDOW_MIN   = "30"  # minutes
      PREDICT_AHEAD_MIN  = "5"
      SCALE_UP_THRESHOLD = "70"
      SCALE_DOWN_THRESHOLD = "30"
    }
  }
}

# EventBridge schedule to trigger the lambda
resource "aws_cloudwatch_event_rule" "scheduler" {
  name                = "${var.project_name}-scheduler"
  schedule_expression = var.optimizer_schedule_cron
}

resource "aws_cloudwatch_event_target" "scheduler_target" {
  rule      = aws_cloudwatch_event_rule.scheduler.name
  target_id = "optimizer-lambda"
  arn       = aws_lambda_function.optimizer.arn
}

resource "aws_lambda_permission" "allow_events" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.optimizer.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.scheduler.arn
}
