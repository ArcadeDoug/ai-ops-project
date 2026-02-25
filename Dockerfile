FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/

RUN mkdir -p data models

CMD cd src && python generate_tickets.py && python model_sla_risk.py
