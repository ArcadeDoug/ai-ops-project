## 30-Second Version
    I built a local AI-assisted ITSM analytics prototype that simulates enterprise queue governance across 500+ sites and 3 regions. It combines SQL-based reporting, a Random Forest model that predicts SLA breach risk with ~0.92 ROC-AUC, and a local LLM that classifies ticket descriptions into severity and recommended routing. The whole project has CI, containerization, and 32 automated tests.

## 60-Second Version
    In my current role, I manage enterprise ticket governance across multiple regions. To expand into AI-enabled operations, I built a full prototype using Python, scikit-learn, and Streamlit.
    I generated a 15,000-ticket synthetic dataset reflecting real enterprise distributions — weighted priorities, realistic aging curves, and injected noise so the ML problem isn't trivially solvable. I trained a Random Forest model that achieves ~0.92 ROC-AUC for SLA breach prediction, with metrics and feature importance logged automatically on each training run. The Streamlit dashboard surfaces high-risk tickets, supports what-if scenario modeling, and displays model performance alongside LLM evaluation results.
    For AI triage, I integrated a local LLM via Ollama with prompt injection defenses and structured output validation. The project includes a Makefile, Dockerfile, GitHub Actions CI, and 32 pytest tests covering data generation and model training.

## What the System Does
    It looks at a ticket's characteristics — region, priority, category, type, and aging days — and predicts the probability that ticket will breach its SLA deadline before it actually happens.

    ** Synthetic Data (generate_tickets.py) **
        Creates 15,000 tickets across 75 technicians, 500 sites, 3 regions. Priority, type, and category use weighted distributions modeled after real enterprise queues. Breach labels are mostly deterministic (aging > SLA target) but ~10-15% of would-breach tickets get "saved" and ~5% of safe tickets breach unexpectedly — this noise makes the ML problem genuinely uncertain.

    ** ML Model (model_sla_risk.py) **
        Random Forest with 400 trees, balanced class weights, stratified 80/20 train-test split. One-hot encodes categorical features with drop_first to avoid multicollinearity. Exports the model, feature list, metrics JSON (ROC-AUC, precision, recall, F1), and a feature importance chart.

    ** Shared Prediction Module (predict.py) **
        Single source of truth for model loading and inference encoding. Uses reindex to align new data columns to the training feature set — fills missing dummies with 0. Both the dashboard and any future scripts import from here.

    ** Dashboard (dashboard.py) **
        Streamlit app with filter-aware KPIs, breach rate by priority chart, top-50 risk-scored tickets table, what-if calculator, model performance tab (loads metrics JSON + feature importance PNG), LLM evaluation tab, and optional AI triage via Ollama.

    ** AI Triage (ai_classify.py) **
        Sends ticket descriptions to a local Ollama LLM (Llama 3.1 8B) via the /api/chat endpoint with separate system/user roles to prevent prompt injection. Defensively extracts JSON from LLM output and validates both required keys and allowed values (category, severity, recommended_queue).

    ** LLM Evaluation (evaluate_llm.py) **
        Batch-classifies 100 sampled tickets, compares predicted category to ground truth, outputs accuracy and a confusion matrix.

## Key Technical Decisions — Why I Made Them
    ** ROC-AUC over accuracy **
        Accuracy is misleading with imbalanced classes. If 60% of tickets don't breach, always predicting "no breach" gets 60% accuracy but is useless. ROC-AUC measures how well the model ranks actual breaches higher than non-breaches, regardless of threshold.

    ** balanced class_weight **
        Upweights the minority breach class during training so the model doesn't learn to just predict the majority class. Works together with ROC-AUC to handle imbalance.

    ** Noise injection in synthetic data **
        Without noise, the model learns the deterministic rule perfectly (~1.0 ROC-AUC) which isn't realistic or impressive. Adding noise makes the prediction task genuinely uncertain and the evaluation meaningful.

    ** RAW_FEATURES as a shared constant **
        The feature list is defined once in model_sla_risk.py and imported by predict.py. This eliminates a class of bugs where training and inference could drift out of sync.

    ** /api/chat over /api/generate for LLM **
        The chat endpoint separates system instructions from user input at the API level. With /api/generate, a malicious ticket description could override the system prompt. This is a real prompt injection defense, not just a best practice checkbox.

    ** Value validation on LLM output **
        The LLM might return "Hardware" instead of "Endpoint" for category. Validating against ALLOWED_VALUES catches this immediately rather than silently counting it as a miss downstream in evaluation.

    ** reindex for feature alignment **
        At inference time, a single ticket might not have all categories present after one-hot encoding (e.g., no "VTC" ticket means no VTC column). reindex ensures the encoded DataFrame matches the training feature set exactly, filling missing columns with 0.

    ** drop_first in one-hot encoding **
        Drops one dummy column per categorical variable to avoid multicollinearity. With 3 regions, you only need 2 columns — the third is implied when both are 0.

## Engineering Practices — What Sets This Apart
    ** CI/CD **
        GitHub Actions runs the full pipeline (generate → train → 32 tests) on every push/PR to main.

    ** Containerization **
        Dockerfile uses python:3.14-slim, installs deps, generates data, and trains the model in one command.

    ** Makefile **
        `make all` runs the full pipeline. `make run` launches the dashboard. `make clean` removes all generated artifacts.

    ** Test Coverage **
        32 pytest tests across two test files. Data generation tests verify schema, distributions, SLA target correctness, breach label consistency, and noise presence. Model tests verify loading, prediction ranges, feature alignment, and the full train/evaluate/save pipeline using tmp_path.

    ** Shared Fixtures **
        conftest.py provides session-scoped fixtures (dataset, trained_model) so expensive operations (CSV load, model load) happen once across all tests.

    ** Metrics Logging **
        Every training run writes model_metrics.json with ROC-AUC, precision, recall, F1. The dashboard reads this file and displays the metrics — no manual reporting.

## ROC-AUC Explained
    A score from 0 to 1 measuring how well the model separates breaches from non-breaches.
    1.0 = perfect, 0.5 = coin flip, above 0.7 is generally useful.

    ** ROC (Receiver Operating Characteristic) **
        A curve: Y-axis = true positive rate (breaches correctly caught), X-axis = false positive rate (non-breaches incorrectly flagged). A good model catches breaches without crying wolf.

    ** AUC (Area Under the Curve) **
        The total area under the ROC curve. One clean number instead of interpreting the whole curve. More area = better model.

    ** Interview-ready answer **
        "I used ROC-AUC because my dataset has imbalanced classes — most tickets don't breach. ROC-AUC measures how well the model ranks actual breaches higher than non-breaches, regardless of decision threshold. I achieved ~0.92, which means the model correctly ranks a randomly chosen breach ticket above a randomly chosen non-breach ticket 92% of the time."

## Random Forest Explained
    An ensemble of 400 decision trees. Each tree gets a random subset of the data and features, independently votes on whether a ticket will breach, and the final prediction is the majority vote.

    ** Why "random" **
        Each tree trains on a different bootstrap sample and considers a random subset of features at each split. This diversity makes the ensemble more robust than any single tree.

    ** Why it works here **
        The breach decision is largely driven by aging_days vs sla_target_days — a threshold-like rule that decision trees naturally learn. The forest handles the noise and interactions between features (e.g., Quotes age differently than Incidents).

    ** Interview-ready answer **
        "I used a Random Forest with 400 trees and balanced class weights. It achieves ~0.92 ROC-AUC on a stratified test set. The model captures the relationship between ticket aging and SLA targets, while the ensemble approach handles the noise I injected to simulate real-world variance from technician intervention and missed escalations."

## Likely Follow-Up Questions
    ** "Why synthetic data instead of real data?" **
        Real ITSM data is sensitive and proprietary. Synthetic data lets me demonstrate the full pipeline — generation, training, evaluation, dashboard integration — without access restrictions. The distributions are modeled after real enterprise patterns from 13+ years of operational experience.

    ** "Why not a more complex model?" **
        Random Forest is interpretable, fast to train, handles mixed feature types well, and the feature importance chart is directly useful for operations teams. For this problem size and feature set, a more complex model (XGBoost, neural net) would add complexity without meaningful performance gain.

    ** "What would you do differently with real data?" **
        Add features: technician workload, time of day, historical breach rate per site, ticket description embeddings. Introduce time-based train/test splits instead of random splits. Add model monitoring for drift detection. Connect to ServiceNow via REST API.

    ** "How does the LLM integration work?" **
        A locally hosted Llama 3.1 8B model classifies ticket descriptions into category, severity, and recommended queue. I use the chat API with separate system/user roles to prevent prompt injection, defensively extract JSON from the response, and validate that returned values are from the allowed set. The evaluation pipeline batch-tests 100 tickets against ground truth.

    ** "What's the most interesting engineering challenge you solved?" **
        Feature alignment between training and inference. During training, one-hot encoding creates columns for all categories present in the dataset. At inference time, a single ticket might only have one category, producing fewer columns. Using reindex with fill_value=0 ensures the feature set always matches. I extracted this into a shared module (predict.py) with a shared constant (RAW_FEATURES) so training and inference can't drift out of sync.
