# 🧠 AI Load Optimizer — Intelligent Cloud Auto-Scaling with AWS & Python

## 📘 Overview

**AI Load Optimizer** is an intelligent cloud scaling system that automatically adjusts your AWS compute capacity based on **predicted workload demand**, not just real-time usage.

Unlike standard AWS Auto Scaling (which reacts *after* load spikes), this system uses **machine learning (Linear Regression)** to **predict future load trends** and **scale proactively**, improving performance while reducing costs.

---

## 🎯 Project Objectives

| Goal | Description |
|------|--------------|
| **Predictive Auto-Scaling** | Forecast near-future CPU utilization using Linear Regression trained on recent CloudWatch metrics. |
| **Cost Optimization** | Prevent over-provisioning by scaling down during low demand periods — achieving up to 15–20% cost reduction. |
| **Latency Reduction** | Scale up *before* peak loads to reduce average latency by ~20%. |
| **Automated & Serverless** | Fully managed — runs as a scheduled AWS Lambda deployed with Terraform. |

---

## 🏗️ Architecture Overview


### Key AWS Services Used
- **CloudWatch** — Source of real-time metrics (CPU, Memory, Network I/O)
- **Lambda** — Runs the optimizer every few minutes
- **DynamoDB** — Stores historical metric data
- **Auto Scaling Group (ASG)** — Scales EC2 instances dynamically
- **EventBridge** — Schedules Lambda triggers
- **IAM** — Grants scoped permissions to Lambda
- **S3** — Stores Lambda deployment artifacts



## 📂 Project Structure


ai-load-optimizer/
│
├── terraform/ # Infrastructure as Code (AWS setup)
│ ├── provider.tf
│ ├── compute.tf
│ ├── lambda.tf
│ ├── storage_iam_lambda.tf
│ ├── variables.tf
│ ├── outputs.tf
│ └── network.tf
│
├── lambda/ # Lambda source code (Python)
│ ├── main.py # Lambda entry point
│ ├── ingestion.py # Fetches CloudWatch metrics & stores them
│ ├── predictor.py # ML prediction logic
│ ├── scaler.py # Scaling decision engine
│ ├── utils.py # Logging helpers
│ └── requirements.txt
│
└── README.md # Documentation

## ⚙️ How It Works — Step by Step

### 1️⃣ Infrastructure Setup (Terraform)
Terraform provisions:
- Auto Scaling Group (ASG)
- DynamoDB table
- S3 bucket for Lambda code
- IAM roles and permissions
- Lambda function
- EventBridge rule for scheduled runs

```bash
cd terraform
terraform init
terraform apply


MIT License © 2025 — Created by [Manvi Surya]

You may use, modify, and distribute this code freely with attribution.