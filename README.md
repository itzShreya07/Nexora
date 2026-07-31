# Nexora – Hybrid Fraud Intelligence Platform

An enterprise-grade fraud detection and investigation platform that combines Rule-Based Detection, Machine Learning, Explainable AI, Case Management, Fraud Analytics, and Graph-Based Fraud Intelligence to detect, investigate, and manage financial fraud.

---

# Overview

Nexora is a full-stack fraud intelligence platform designed to simulate how modern banks and fintech organizations detect, investigate, and respond to fraudulent financial transactions.

Rather than relying on a single detection technique, Nexora combines expert-defined business rules with machine learning predictions to produce an accurate, explainable, and actionable fraud assessment.

The platform provides:

- Hybrid Risk Scoring
- Rule-Based Fraud Detection
- Machine Learning Prediction
- SHAP Explainability
- Automated Case & Alert Management
- Investigation Workflow
- Analytics Dashboard
- Reporting System
- Graph-Based Fraud Intelligence (Neo4j)

---

# Features

## Hybrid Fraud Detection

Combines:

- Rule Engine
- Machine Learning
- Hybrid Risk Score

to improve fraud detection accuracy.

---

## Rule Engine

Implements expert-defined fraud detection rules, including:

- High Amount Transactions
- Velocity Detection
- Device Switching
- Geographic Anomalies
- Spending Behaviour Analysis

Each rule contributes to the overall fraud score.

---

## Machine Learning Detection

Uses a trained CatBoost model to generate fraud probability.

Features include:

- Feature Engineering
- Fraud Probability
- Fraud Classification
- Confidence Score

---

## Explainable AI

Integrates SHAP to explain every ML prediction.

Investigators can view:

- Top contributing features
- Feature importance ranking
- Human-readable explanations

---

## Hybrid Risk Scoring

Combines:

- Rule Score
- ML Probability

to calculate:

- Unified Risk Score
- Risk Level

Supported risk levels:

- LOW
- MEDIUM
- HIGH
- CRITICAL

---

## Automatic Case Creation

Transactions classified as HIGH or CRITICAL automatically generate:

- Fraud Case
- Fraud Alert
- Investigation Workflow

---

## Case Management

Supports the complete investigation lifecycle.

Workflow:

```
OPEN
   ↓
ASSIGNED
   ↓
UNDER REVIEW
   ↓
ESCALATED
   ↓
RESOLVED

or

FALSE POSITIVE
```

Features include:

- Investigator Assignment
- Investigation Logs
- Workflow Validation
- Resolution Notes
- Audit Trail

---

## Alerts & Notifications

Automatically creates alerts for suspicious transactions.

Includes:

- Alert Management
- Notification Queue
- Resolution Tracking

---

## Transaction Investigation

Detailed transaction page displaying:

- Transaction Information
- Customer Details
- Account Details
- Risk Assessment
- Rule Score
- ML Probability
- Unified Risk Score
- SHAP Explanation
- Related Case
- Related Alert

---

## Dashboard

Provides a real-time overview of fraud operations.

Displays:

- Total Transactions
- Fraud Cases
- Active Alerts
- High Risk Transactions
- Notifications
- Investigator Summary

---

## Analytics

Includes enterprise analytics such as:

- SLA Metrics
- Investigator Performance
- Investigator Workload
- Case Status Distribution
- Priority Distribution
- Resolution Overview
- Fraud Insights

Built using Recharts.

---

## Reports

Supports report generation for:

- Transactions
- Fraud Cases
- Alerts
- Risk Scores

Includes CSV export functionality.

---

## Investigation Logs

Maintains a complete audit trail of investigator actions.

Tracks:

- Investigator
- Timestamp
- Status Changes
- Comments
- Notes

---

## Fraud Simulator

Generates realistic financial transactions for:

- Testing
- Model Training
- Stress Testing
- Demonstrations

---

## Graph-Based Fraud Intelligence

Powered by Neo4j for relationship-based fraud detection.

Supports:

- Shared Devices
- Shared IP Addresses
- Shared Merchants
- Money Mule Detection
- Fraud Ring Detection
- Circular Transfers
- Connected Accounts
- Fraud Clusters

Provides an interactive graph for fraud investigation.

---

# System Architecture

```
                Transaction

                      │

                      ▼

           Rule-Based Detection
                      │
                      ▼

          Machine Learning Model
                      │
                      ▼

          Hybrid Risk Calculation
                      │
                      ▼

             Risk Classification
                      │
      ┌───────────────┴───────────────┐
      ▼                               ▼

 Create Fraud Case             Create Alert

      ▼                               ▼

 Investigation Workflow      Notification Queue

      ▼

 Analytics & Reports

      ▼

 Neo4j Fraud Intelligence
```

---

# Technology Stack

## Frontend

- React
- TypeScript
- React Router
- Axios
- Recharts

## Backend

- FastAPI
- SQLAlchemy
- Pydantic
- Python

## Machine Learning

- CatBoost
- SHAP
- Pandas
- NumPy
- Joblib

## Databases

- PostgreSQL
- Neo4j

## Development Tools

- Git
- GitHub
- VS Code
- Gemini CLI
- Postman

---

# Project Structure

```
Nexora

├── backend
│   ├── api
│   ├── core
│   ├── graph
│   ├── ml
│   ├── models
│   ├── rules
│   ├── schemas
│   ├── services
│   └── monitoring
│
├── frontend
│   └── src
│       ├── api
│       ├── components
│       ├── context
│       ├── pages
│       └── types
│
├── simulator
│
└── README.md
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/your-username/nexora.git
cd nexora
```

## Backend

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

Windows

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the backend:

```bash
uvicorn app.main:app --reload
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

## PostgreSQL

Create a PostgreSQL database and configure the connection in:

```
backend/app/core/database.py
```

## Neo4j

Start Neo4j Desktop or Neo4j Aura and configure the connection details in the graph module.

---

# API Modules

- Transactions
- Risk Scores
- Cases
- Alerts
- Dashboard
- Analytics
- Reports
- Notifications
- Investigation Logs
- Graph Intelligence

---

# Fraud Detection Workflow

```
Create Transaction
        │
        ▼
Rule Engine
        │
        ▼
Machine Learning
        │
        ▼
Hybrid Risk Score
        │
        ▼
HIGH / CRITICAL ?
        │
 ┌──────┴──────┐
 ▼             ▼

Create Case   Create Alert

        │
        ▼

Assign Investigator

        │
        ▼

Investigation

        │
        ▼

Resolution

        │
        ▼

Reports & Analytics

        │
        ▼

Graph-Based Fraud Intelligence
```

---

# Future Enhancements

- JWT Authentication
- Role-Based Access Control (RBAC)
- Real-Time Notifications using WebSockets
- Continuous Model Retraining
- ML Drift Monitoring
- Email and Slack Notifications
- Docker Deployment
- Kubernetes Support
- Advanced Graph Risk Scoring
- Interactive Fraud Network Visualization

---

# Project Screens

- Dashboard
- Transactions
- Transaction Details
- Risk Assessment
- SHAP Explainability
- Cases
- Investigation Workflow
- Analytics
- Reports
- Fraud Network Intelligence

---

# Author

**R D SHREYA LAKSHMI**
**A PRIYANKAA**

Nexora is a full-stack fraud intelligence platform demonstrating hybrid fraud detection, explainable AI, investigation workflows, analytics, reporting, and graph-based fraud analysis using modern software engineering and machine learning techniques.

---

# License

This project is intended for educational, research, and portfolio purposes.
