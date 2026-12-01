# Sovereign Auditor - Architecture Design

The Sovereign Auditor is a governance and observability layer designed to sit between an AI agent and its tools. It focuses on "Friction Detection"—identifying when an agent is struggling, ignoring instructions, or looping.

## 1. High-Level Architecture

The Auditor operates as a **Middleware Wrapper**. Instead of the agent calling tools directly, it calls them through the Auditor.

`Agent` -> `Auditor (Governance Engine)` -> `Tool Implementation` -> `Auditor (Friction Logger)` -> `Agent`

## 2. Core Components

### A. Governance Engine (`governance_engine.py`)
- **Interception**: Wraps tool calls to inspect arguments before execution.
- **Compliance Check**: Compares tool calls against a set of "Governance Rules" (e.g., "Never call `trade` without `risk_check`").
- **Parameter Audit**: Detects if the agent is ignoring required parameters or using hallucinated ones.

### B. Friction Logger (`friction_logger.py`)
- **Event Capture**: Logs specific "Friction Events":
    - `SILENT_DETOUR`: When an agent achieves a goal but takes an unnecessarily complex path.
    - `RULE_VETO`: When the Governance Engine blocks a call.
    - `LOOP_DETECTION`: When the same tool is called with the same parameters 3+ times.
    - `PARAMETER_FRICTION`: When a tool returns an error due to invalid arguments multiple times.
- **Storage**: Writes events to a structured JSONL log for temporal analysis.

### C. Report Generator (`report_generator.py`)
- **Analysis**: Aggregates logs to find the "Highest Friction" tools and patterns.
- **Output**: Generates a human-readable Friction Report summarizing agent efficiency and compliance.

## 3. Data Flow

1. **Request**: Agent requests `tool_x(param=1)`.
2. **Intercept**: `GovernanceEngine` checks if `tool_x` is allowed in current state.
3. **Execution**: Tool is executed.
4. **Observation**: `FrictionLogger` records:
    - Time to completion.
    - Whether it was a retry.
    - Result status (Success/Fail).
5. **Feedback**: Auditor returns result to agent + adds a "hidden" governance metadata tag to the trace.
