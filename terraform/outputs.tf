output "dynamodb_table_name" {
  value = aws_dynamodb_table.metrics.name
}

output "asg_name" {
  value = aws_autoscaling_group.app_asg.name
}

output "lambda_name" {
  value = aws_lambda_function.optimizer.function_name
}
