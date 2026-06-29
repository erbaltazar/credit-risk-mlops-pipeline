# Real-Time Global Credit Risk & Fraud MLOps Pipeline

## Project Overview

Real-time, production-grade fraud detection pipeline specifically designed around global transaction data that prioritizes building modular data-validation guardrails and tracking experiment history via MLflow to align with the kind of strict model governance standards required by regulators like MAS (Monetary Authority of Singapore).

### Key Architectural Pillars

* **Production-Grade MLOps:** Full model lineage, parameter logging, and artifact tracking managed through MLflow.
* **Global Scale Feature Engineering:** Robust processing of multi-currency, multi-timezone transaction streams, converting local metrics to standardized baseline indicators (UTC/USD equivalents) to track cross-border velocity.
* **Defensive Data Governance:** Strict data-validation guardrails that programmatically enforce data types, currency allowances, and threshold limits before data hits inference engines.

## ☁️ Target Cloud Architecture (AWS)

To support global scalability and high availability, the local pipeline is designed to seamlessly transition to an enterprise cloud footprint:
* **Compute & Execution:** Packaged via Docker and deployed to **AWS SageMaker Pipelines** / **ECS** for isolated, reproducible pipeline runs.
* **Model Artifact Registry:** Centralized experiment and model binary tracking backed by **AWS S3** as the remote MLflow artifact store.
* **Container Registry:** Automated image compilation pushed directly to **AWS ECR (Elastic Container Registry)** via GitHub Actions CI/CD.
