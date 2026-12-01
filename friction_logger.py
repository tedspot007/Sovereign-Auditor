import json
import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class FrictionEvent:
    event_type: str  # SILENT_DETOUR, RULE_VETO, LOOP_DETECTION, PARAMETER_FRICTION
    tool_name: str
    arguments: Dict[str, Any]
    timestamp: str
    details: str
    severity: str = "MEDIUM"

class FrictionLogger:
    def __init__(self, log_file: str = "friction_events.jsonl"):
        self.log_file = log_file

    def log_event(self, event_type: str, tool_name: str, arguments: Dict[str, Any], details: str, severity: str = "MEDIUM"):
        event = FrictionEvent(
            event_type=event_type,
            tool_name=tool_name,
            arguments=arguments,
            timestamp=datetime.datetime.now().isoformat(),
            details=details,
            severity=severity
        )

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(event)) + "\n")

        print(f"[AUDITOR] Logged {event_type} for {tool_name}: {details}")

    def get_events(self) -> List[Dict[str, Any]]:
        events = []
        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                for line in f:
                    events.append(json.loads(line))
        except FileNotFoundError:
            pass
        return events
