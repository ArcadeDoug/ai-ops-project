# AI-Enabled ITSM Operations Analytics Platform
    A local AI-powered analytics platform that simulates enterprise IT service management (ITSM) queue governance — combining SQL-based reporting, machine learning for predictive SLA breach scoring, and an LLM-integrated triage assistant. Built from 13+ years of hands-on experience managing real enterprise IT operations.
    
## The Problem
    Enterprise IT operations teams manage hundreds of tickets across distributed sites and technicians. Identifying which tickets are at risk of breaching SLA deadlines typically happens *after* the deadline has passed — a reactive approach that damages compliance metrics and customer satisfaction.

    This prototype demonstrates how predictive analytics and AI-assisted triage can shift operations from reactive reporting to proactive risk management.
    
## What It Does
    ** Synthetic Data Generator **
        Creates a realistic 15,000-ticket dataset modeling 75+ technicians, 500+ sites, and 3 national regions with weighted priority distributions and realistic noise 
    
    ** SQL Analytics (DuckDB) **
        Computes breach rates, aging trends, and regional KPIs using SQL queries
    
    ** ML Breach Prediction (Random Forest) **
        Predicts SLA breach probability for each ticket based on its attributes; logs metrics and feature importance
    
    ** Interactive Dashboard (Streamlit) **
        Surfaces high-risk tickets with filtering, predicted risk scores, what-if scenario modeling, and model/LLM evaluation insights
    
    ** AI Triage Assistant (Ollama LLM) **
        Classifies ticket descriptions into category, severity, and recommended queue using a locally hosted LLM
    
    ** LLM Evaluation Pipeline ** 
        Batch-classifies 100 sampled tickets and generates accuracy metrics + confusion matrix against ground truth
        
## Dashboard Preview
    > **Screenshots coming soon** — showing the main dashboard with filters, risk scoring table, what-if calculator, and model performance insights.
    <!-TODO: Add 2-3 screenshots here -->
    <!-![Dashboard Overview](docs/screenshots/dashboard_overview.png) -->
    <!-![What-If Calculator](docs/screenshots/whatif_calculator.png) -->
    <!-![AI Triage Output](docs/screenshots/ai_triage.png) -->
    
## Tech Stack
    ** Python 3.14 **
        Core language
    
    ** Pandas **
        Data manipulation and feature engineering
    
    ** DuckDB **
        SQL analytics engine (lightweight, no server required)
    
    ** scikit-learn **
        Random Forest classifier with ROC-AUC evaluation
    
    ** matplotlib **
        Feature importance visualization
    
    ** Streamlit **
        Interactive dashboard framework
    
    ** Ollama **
        Local LLM runtime (Llama 3.1 8B for ticket classification)
    
    ** Faker **
        Realistic synthetic data generation
    
    ** pytest ** 
        Test suite (32 tests covering data generation and model training)
    
    ** Docker ** 
        Containerized pipeline via `python:3.14-slim`
    
    ** GitHub Actions **
        CI pipeline (generate → train → test)
        
## Model Performance
    The synthetic dataset introduces realistic noise (~10–15% of would-breach tickets are "saved" by technician intervention, ~5% of safe tickets breach unexpectedly), making the prediction task genuinely uncertain. Metrics are logged to `data/model_metrics.json` on each training run and surfaced in the dashboard.

    | Metric                    | Typical Score |
    |---------------------------|---------------|
    | ROC-AUC                   |    ~0.92      |
    | Precision (breach class)  |    ~0.87      |
    | Recall (breach class)     |    ~0.90      |
    | F1 (breach class)         |    ~0.88      |

### Interpreting These Results
    The model derives most of its signal from `aging_days` relative to `sla_target_days`, but the injected noise prevents perfect classification — mirroring a real environment where technician workload, dependency chains, and customer escalations create variance the feature set can't fully capture.

    ** In a production environment ** 
        the model would train on historical ticket data with even more hidden variables — making the ML model genuinely valuable for prioritizing operational attention.
        
## How to Run
### Prerequisites
    pip install -r requirements.txt

    For AI triage functionality, install [Ollama](https://ollama.ai/) and pull a model:
    ollama pull llama3.1:8b

### Quick Start (Makefile)
    make all        # generate data → train model → run tests
    make run        # launch Streamlit dashboard

### Step by Step
    cd src

    # 1. Generate synthetic ticket data
    python generate_tickets.py

    # 2. (Optional) Run SQL analytics
    python analysis_duckdb.py

    # 3. Train the SLA breach prediction model
    python model_sla_risk.py

    # 4. Launch the interactive dashboard
    streamlit run dashboard.py

### Docker
    docker build -t itsm .
    docker run itsm          # generates data + trains model

### Tests
    python -m pytest tests/ -v    # 32 tests across data generation and model training
        
## Project Structure
    ai_ops_project/
    ├── src/
    │   ├── generate_tickets.py         # Synthetic data generator
    │   ├── model_sla_risk.py           # ML model training & evaluation
    │   ├── predict.py                  # Shared prediction module (model loading + inference)
    │   ├── dashboard.py                # Streamlit dashboard
    │   ├── ai_classify.py              # LLM ticket classification
    │   ├── evaluate_llm.py             # LLM evaluation pipeline
    │   └── analysis_duckdb.py          # SQL-based analytics queries
    ├── tests/
    │   ├── conftest.py                 # Shared pytest fixtures
    │   ├── test_generate_tickets.py
    │   └── test_model_sla_risk.py
    ├── data/
    │   ├── synthetic_tickets.csv       # Generated dataset (15K records)
    │   └── model_metrics.json          # Training metrics (ROC-AUC, precision, recall, F1)
    ├── models/
    │   ├── sla_model.joblib            # Trained model artifact
    │   ├── model_features.txt          # Feature column reference
    │   └── feature_importance.png      # Feature importance chart
    ├── .github/workflows/
    │   └── ci.yml                      # GitHub Actions CI pipeline
    ├── Makefile                        # Build targets: data, train, test, run, clean, all
    ├── Dockerfile                      # Containerized pipeline (python:3.14-slim)
    ├── requirements.txt
    └── README.md

## Lessons Learned
    ** Synthetic data reveals your assumptions ** 
        Because I defined the breach rule deterministically, the initial ML model learned it perfectly. Adding realistic noise (~10–15% technician saves, ~5% unexpected breaches) made the prediction task genuinely uncertain and the model evaluation meaningful.

    ** LLM structured output requires defensive parsing ** 
        Even with temperature set to 0.0, local LLMs occasionally produce malformed JSON or add commentary outside the requested schema. The robust JSON extraction logic in `ai_classify.py` was born from real iteration, not theory.

    ** End-to-end integration is harder than any single component ** 
        Getting the model's feature encoding to align between training (`model_sla_risk.py`) and inference (`predict.py`) required careful column alignment with `reindex`. Extracting this into a shared module eliminated a class of bugs where encoding logic could drift between training and serving.

    ** Domain expertise shapes better features ** 
        Understanding that Quotes age differently than Incidents, or that Critical tickets have fundamentally different SLA windows, came directly from operational experience — not from the data alone.
    
## Future Enhancements
    ** Feature expansion ** 
        Include day-of-week, technician workload ratio, historical breach rate per site, and ticket description embeddings as model features

    ** Time-series forecasting ** 
        Predict weekly breach volume trends by region to support staffing and resource allocation decisions

    ** ServiceNow integration concept ** 
        Demonstrate how the pipeline could connect to a ServiceNow instance via REST API for real-world applicability

    ** Dashboard screenshots & demo GIF ** 
        Add visual documentation for hiring managers who won't clone the repo
        
## Background
    This project was built to prototype intelligent automation solutions for the same enterprise IT operations challenges I've encountered over 13+ years of professional experience managing ticket governance, SLA compliance, and operational reporting in U.S. Navy enterprise environments.

    It represents a bridge between deep domain knowledge in IT service management and emerging capabilities in machine learning and AI-assisted decision support.
    
## License
    This project is for portfolio and demonstration purposes.