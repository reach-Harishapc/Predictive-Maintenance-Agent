# Manufacturing Predictive Maintenance Agent

## Problem Statement
**Predictive maintenance**

Unscheduled equipment failures cause costly downtime, production losses, and expensive emergency repairs. Reactive maintenance is inefficient, while preventive maintenance can be wasteful if performed too frequently.

## Solution
An AI agent designed to:
- **Predict equipment failures** before they occur using ML
- **Estimate remaining useful life (RUL)** of components
- **Schedule optimal maintenance windows** to minimize downtime
- **Prioritize maintenance tasks** by criticality and cost
- **Track maintenance history** and asset health

## Tech Stack
- **LangChain**: Agent orchestration
- **Google Gemini**: LLM for maintenance recommendations
- **Scikit-learn**: ML for failure prediction (Random Forest)
- **Flask**: Maintenance dashboard
- **SQLite**: Asset and maintenance tracking

## Key Features
- Failure prediction with confidence scores
- Remaining Useful Life (RUL) estimation
- Maintenance scheduling optimization
- Cost-benefit analysis
- Asset health tracking
