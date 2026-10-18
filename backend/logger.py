import json
from datetime import datetime
from pathlib import Path


LOG_FILE = Path(__file__).parent.parent / "data" / "chat_logs.jsonl"


def log_chat(
    route,
    llm_called,
    latency,
    input_tokens=None,
    output_tokens=None,
    cost=None
):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "route": route,
        "llm_called": llm_called,
        "latency_seconds": round(latency, 3),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": cost
    }

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry) + "\n")