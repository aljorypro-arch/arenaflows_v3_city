# 🧠 Cognitive Roadmap

> [!IMPORTANT]
> **Status:** Phase 2 & 3 are design-only. No production activation is permitted until fully validated in Replay/Paper environments.

This document serves as the engineering reference for the development of advanced cognitive layers in ArenaFlows (Phase 2 & 3). These components are designed to be **Additive** and fully compatible with the Message Bus (Event-Driven Architecture).

---

## 🌳 Phase 2: Tree of Thoughts (ToT)

### Goal:
To enable the system to explore multiple trading scenarios (hypotheses) before making a final decision, reducing the bias toward a single path.

### Future Components:
- **`ThoughtGenerator`**: A module that subscribes to `MARKET.STRUCTURE_CHANGE` events.
- **`ScenarioEvaluator`**: Performs rapid simulation for each cognitive path.

### Proposed Events:
1. `COGNITION.SCENARIO_PROPOSED`: Publishes a scenario (e.g., "What if this breakout is fake?").
2. `COGNITION.SYNTHESIS_REQUESTED`: Request for judges to evaluate the set of scenarios.

### Integration Mechanism (Event-Driven):
Scenarios are injected as "Enrichment" events for the `TriggerQueue`. Instead of the Court having a single trigger, it will have a "Trigger Matrix" to select the statistically superior path.

> [!CAUTION]
> Initial ToT evaluation must run in Simulation/Replay mode before any live-court exposure to prevent heavy resource consumption during live market hours.

---

## 🔄 Phase 3: Self-Refine Loop

### Goal:
To create a "Continuous Learning" system that critiques past decisions based on actual outcomes and adjusts behavior programmatically.

### Future Components:
- **`PostMortemAnalyst`**: Analyzes the gap between prediction (Reasoning) and reality (PnL).
- **`WeightOptimizer`**: Proposes intelligent adjustments to judge weights (Karma) based on the critique.

### Proposed Events:
1. `POST_MORTEM.COMPLETED`: A technical report on why the previous reasoning succeeded or failed.
2. `LEARNING.WEIGHT_ADJUSTMENT_PROPOSED`: A sovereign proposal to adjust court weights.

### Integration Mechanism:
This engine runs periodically or upon trade closure (`TRADE.CLOSED`). It does not interfere with live execution but feeds the `KarmaLedger` with smart signals to improve accuracy in future sessions.

> [!WARNING]
> Output of the `WeightOptimizer` must be a proposal event only, requiring explicit sovereign approval before any weight change is applied.

---

## 🛡️ Sovereign Constraints & Risks

- **Decoupling:** All cognitive components must remain decoupled. Their failure must not halt trading.
- **Gradual Control (Feature Flags):** All future cognitive components must be behind programmatic switches (Feature Flags / Config Switches) to allow gradual activation and testing in simulation environments (Replay / Paper Trading) before live deployment.
- **Decision Sovereignty:** Cognitive components only propose and "explain." Final authority always remains with `SovereignGate`.
- **Latency:** Thinking processes must not consume time that affects the real-time execution in the market.

---

**Engineering Note:** This roadmap is prepared to be implemented as future "Plugins" without requiring a rewrite of the Core source code.
