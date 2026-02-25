# Classifies ITSM ticket descriptions into structured triage output
# via a locally hosted Ollama LLM. Uses the /api/chat endpoint to
# separate system instructions from user input (prompt injection defense).
# Includes defensive JSON parsing and value validation.

import json
import requests
from typing import Dict, Any

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.1:8b"  # change if your pulled model name differs

# System prompt constrains the LLM to return only valid JSON
SYSTEM_RULES = """You are an ITSM ticket triage assistant.
Return ONLY valid JSON with the schema:
{
  "category": "Print|VTC|Network|Endpoint|Access|Other",
  "severity": "Low|Medium|High|Critical",
  "recommended_queue": "East|Central|West",
  "summary": "short one-sentence summary",
  "next_action": "short recommended next step"
}
No extra keys. No markdown. No commentary."""

# Allowed values for validated fields — free-text fields (summary, next_action) are unconstrained
ALLOWED_VALUES = {
    "category": {"Print", "VTC", "Network", "Endpoint", "Access", "Other"},
    "severity": {"Low", "Medium", "High", "Critical"},
    "recommended_queue": {"East", "Central", "West"},
}


def classify_ticket(description: str, region_hint: str = "") -> Dict[str, Any]:
    user_message = f"Ticket description:\n{description}\n\nRegion hint (may be blank): {region_hint}"

    # Separate system and user roles so user content can't override instructions
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_RULES},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
        "options": {
            "temperature": 0.0  # deterministic output for reproducibility
        }
    }

    r = requests.post(OLLAMA_URL, json=payload, timeout=60)
    r.raise_for_status()

    text = r.json().get("message", {}).get("content", "").strip()

    # Defensive JSON extraction — LLMs sometimes wrap JSON in commentary.
    # Slice from first "{" to last "}" to isolate the JSON object.
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"Model did not return JSON. Raw response:\n{text}")

    json_text = text[start:end+1]
    data = json.loads(json_text)

    # Validate required keys are present
    required = {"category", "severity", "recommended_queue", "summary", "next_action"}
    missing = required - set(data.keys())
    if missing:
        raise ValueError(f"Missing keys {missing}. Parsed JSON:\n{data}")

    # Validate constrained fields contain allowed values
    for field, allowed in ALLOWED_VALUES.items():
        value = data.get(field)
        if value not in allowed:
            raise ValueError(f"Invalid {field}: '{value}'. Allowed: {allowed}")

    return data


if __name__ == "__main__":
    sample = "Print issue reported at Site_0042. User notes: printer is stuck in a reboot loop after toner replacement."
    out = classify_ticket(sample, region_hint="East")
    print(json.dumps(out, indent=2))
