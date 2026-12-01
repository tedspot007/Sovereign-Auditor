from friction_logger import FrictionLogger
from collections import Counter

class ReportGenerator:
    def __init__(self, logger: FrictionLogger):
        self.logger = logger

    def generate_friction_report(self) -> str:
        events = self.logger.get_events()
        if not events:
            return "No friction events recorded."

        total_events = len(events)
        type_counts = Counter(e['event_type'] for e in events)
        tool_counts = Counter(e['tool_name'] for e in events)

        report = []
        report.append("=== SOVEREIGN AGENT AUDITOR: FRICTION REPORT ===")
        report.append(f"Total Friction Events: {total_events}")
        report.append("\n--- Event Breakdown ---")
        for event_type, count in type_counts.items():
            report.append(f"{event_type}: {count}")

        report.append("\n--- Highest Friction Tools ---")
        for tool, count in tool_counts.most_common(5):
            report.append(f"{tool}: {count} events")

        report.append("\n--- Detailed Event Log (Recent 10) ---")
        for e in events[-10:]:
            report.append(f"[{e['timestamp']}] {e['severity']} | {e['event_type']} | {e['tool_name']} | {e['details']}")

        return "\n".join(report)

if __name__ == "__main__":
    # Simple test run
    from friction_logger import FrictionLogger
    from governance_engine import GovernanceEngine

    logger = FrictionLogger()
    engine = GovernanceEngine(logger)

    # Define a dummy tool
    def mock_trade(symbol: str, amount: float):
        if amount > 1000:
            raise ValueError("Amount too high")
        return f"Traded {amount} of {symbol}"

    # Wrap the tool
    audited_trade = engine.wrap_tool(mock_trade, "mock_trade")

    # Define a rule: no trades over 1000 (veto)
    engine.add_rule(lambda name, args: args.get('amount', 0) <= 1000)

    print("Testing RULE_VETO...")
    print(audited_trade(symbol="AAPL", amount=5000))

    print("\nTesting PARAMETER_FRICTION...")
    try:
        # This should fail if we didn't have the rule, but since we do,
        # the rule blocks it first. Let's disable the rule for a moment.
        engine.rules = []
        audited_trade(symbol="AAPL", amount=2000) # This triggers the ValueError in mock_trade
    except ValueError as e:
        print(f"Caught expected error: {e}")

    print("\nTesting LOOP_DETECTION...")
    for _ in range(3):
        audited_trade(symbol="MSFT", amount=100)

    # Generate report
    rep_gen = ReportGenerator(logger)
    print("\n" + rep_gen.generate_friction_report())
