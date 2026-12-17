import json
import os
from datetime import datetime, timezone

LOG_PATH = os.path.join(os.path.dirname(__file__), "log.json")


def _load_log(log_path):
    if not os.path.exists(log_path):
        return []

    with open(log_path, "r", encoding="utf-8") as file:
        text = file.read().strip()

    return json.loads(text) if text else []


def check_duplicate(sending_app, control_id, log_path=LOG_PATH):

    log = _load_log(log_path)

    duplicate = any(
        message["sending_app"] == sending_app
        and message["control_id"] == control_id
        for message in log
    )

    log.append({
        "sending_app": sending_app,
        "control_id": control_id,
        "status": "duplicate" if duplicate else "received",
        "processed_at": datetime.now(timezone.utc).isoformat()
    })

    with open(log_path, "w", encoding="utf-8") as file:
        json.dump(log, file, indent=2)

    return duplicate
