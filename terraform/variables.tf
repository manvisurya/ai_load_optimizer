variable "aws_region" {
  type    = string
  default = "eu-central-1" 
}

variable "project_name" {
  type    = string
  default = "ai-load-optimizer"
}

variable "optimizer_schedule_cron" {
  description = "Cron expression or rate for EventBridge (e.g., rate(1 minute) or cron(...))"
  type        = string
  default     = "rate(1 minute)"
}

variable "desired_capacity" {
  type    = number
  default = 1
}

variable "min_size" {
  type    = number
  default = 1
}

variable "max_size" {
  type    = number
  default = 4
}

# S3 object for lambda packaging 
variable "lambda_src_dir" {
  type    = string
  default = "../lambda"
}
