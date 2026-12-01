from typing import Any, Dict, Callable
from friction_logger import FrictionLogger

class GovernanceEngine:
    def __init__(self, logger: FrictionLogger):
        self.logger = logger
        self.call_history = {} # tool_name -> [args_hash]
        self.rules = []

    def add_rule(self, rule_fn: Callable[[str, Dict[str, Any]], bool]):
        """Add a rule that returns True if the call is compliant, False otherwise."""
        self.rules.append(rule_fn)

    def _check_loop(self, tool_name: str, arguments: Dict[str, Any]) -> bool:
        args_hash = hash(frozenset(arguments.items()))
        if tool_name not in self.call_history:
            self.call_history[tool_name] = []

        self.call_history[tool_name].append(args_hash)

        # Check if the last 3 calls were identical
        if len(self.call_history[tool_name]) >= 3:
            if self.call_history[tool_name][-1] == self.call_history[tool_name][-2] == self.call_history[tool_name][-3]:
                return True
        return False

    def wrap_tool(self, tool_func: Callable, tool_name: str):
        def wrapped(*args, **kwargs):
            # 1. Compliance Check
            for rule in self.rules:
                if not rule(tool_name, kwargs):
                    self.logger.log_event(
                        "RULE_VETO",
                        tool_name,
                        kwargs,
                        "Call blocked by governance rule.",
                        "HIGH"
                    )
                    return {"error": "Governance Veto: This action violates a system rule."}

            # 2. Loop Detection
            if self._check_loop(tool_name, kwargs):
                self.logger.log_event(
                    "LOOP_DETECTION",
                    tool_name,
                    kwargs,
                    "Agent is repeating the same tool call sequence.",
                    "HIGH"
                )
                # We allow it to run but flag it for the auditor report

            # 3. Execution
            try:
                result = tool_func(*args, **kwargs)
                return result
            except Exception as e:
                self.logger.log_event(
                    "PARAMETER_FRICTION",
                    tool_name,
                    kwargs,
                    f"Tool error: {str(e)}",
                    "MEDIUM"
                )
                raise e

        return wrapped
