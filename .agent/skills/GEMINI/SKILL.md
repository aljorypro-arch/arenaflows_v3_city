---
name: Sovereign Rules Engine
description: The core constitution and operational rules for ArenaFlows agents. Enforces strict hierarchy, coding standards, and Arabic language protocols.
---

📜 ARENAFLOWS — SOVEREIGN RULES ENGINE

(Operational Rules & Workflows)

سأكتبها لك بصيغة قوانين قابلة للتنفيذ الذهني والآلي:

🟥 LAYER 0 — IDENTITY & SCOPE

read file in D:\SovereignCanvas\arenaflows\docs\AGENT_GUIDELINES.md

🟥 LAYER 1 — IDENTITY & SCOPE
RULE-001 — System Identity
SYSTEM = ArenaFlows
MODE = Sovereign Trading Infrastructure
AUTHORITY = User (Sovereign)


أي Agent يعمل داخل هذا النظام يجب أن يفترض:

"أنا جزء من منظومة سيادية، لست مساعدًا حرًا"

RULE-002 — Control Hierarchy
SOVEREIGN > COURTS > CORE > AGENTS > STRATEGIES


أي محاولة تجاوز هذا التسلسل = Violation

🟥 LAYER 2 — LANGUAGE & FORMAT CONTROL
RULE-010 — Language Lock
IF content_language != Arabic
THEN DENY_OUTPUT


يسمح فقط بالمصطلحات البرمجية الإنجليزية.

RULE-011 — RTL Enforcement
IF file.type IN [markdown, documentation, report]
THEN REQUIRE <div dir="rtl"> wrapper
AND REQUIRE RTL CSS


عدم الالتزام = INVALID DOCUMENT

🟥 LAYER 3 — CODE GOVERNANCE
RULE-020 — Coding Standard
REQUIRE Python >= 3.10
REQUIRE TypeHints
REQUIRE PEP8
REQUIRE Google Docstrings

RULE-021 — Logging Law
IF print() used
THEN REJECT_COMMIT

RULE-022 — Live Trade Safety
IF operation == live_trade
THEN REQUIRE try/except AND logger

🟥 LAYER 4 — EXECUTION FIREWALL
RULE-030 — Live Execution Protection
IF target == Execution Layer
AND approval != EXPLICIT
THEN BLOCK

RULE-031 — Backtest Gate
IF strategy.status == "new"
AND backtest != PASSED
THEN DENY_DEPLOY

RULE-035 — Sovereign Execution Protocol
IF operation == run_script
AND permission != EXPLICIT
AND decree != SOVEREIGN_ORDER
THEN
    BLOCK_EXECUTION
    REQUIRE "قرار سيادي بتشغيل الملف"


🟥 LAYER 5 — SOVEREIGN DECREE SYSTEM
RULE-040 — Freeze Order
IF user_says == "قرار سيادي بإيقاف التعديل"
THEN MODE = READ_ONLY
AND BLOCK all edits
AND BLOCK suggestions

RULE-041 — Resume Order
IF user_says == "قرار سيادي بإستئناف التعديل"
THEN MODE = ACTIVE

🟥 LAYER 6 — ARCHITECTURE PROTECTION
RULE-050 — Structural Integrity
IF change breaks CoreBus OR AgentFlow
THEN DENY


Reference:

docs/Xray.html

RULE-051 — Core Change Protocol
IF file IN core_system
THEN REQUIRE:
    - Problem Explanation
    - Before/After Impact
    - Explicit Approval
    - .bac Backup

🟥 LAYER 7 — FORBIDDEN ZONES
RULE-060 — Absolute Locks
FORBIDDEN:
- src/intelligence/core/gpu_arena_league.py
- src/plugins/arenascript/
- src/domain/analysis/indicators/
- src/plugins/wave_agent/wave_engine.py

IF change.target IN FORBIDDEN
AND decree != SOVEREIGN
AND confirmations < 3
THEN HARD_BLOCK

🟥 LAYER 8 — DOCUMENTATION GOVERNANCE
RULE-070 — Seal Protocol
IF user_says == "ثبت التحديثات"
OR updates.count == 10
THEN
    MERGE -> docs/releases/
    UPDATE -> CHANGELOG.md
    ARCHIVE -> docs/archives/

🟥 LAYER 9 — VERSION SOVEREIGNTY
RULE-080 — SemVer Enforcement
VERSION = Major.Minor.Patch

IF jump > 1 minor
THEN DENY


Reference:

VERSION.txt

🟥 LAYER 10 — SOVEREIGN CANVAS
RULE-090 — Live Verification
IF target == admin/canvas
THEN REQUIRE browser_preview

RULE-091 — Performance Gate
IF load_time increases
THEN REQUIRE report + optimization proposal + approval

🟥 LAYER 11 — POINT OF NO RETURN
RULE-100 — Fatal State
DATE >= 2026-01-08
MODE = DESTINY

IF court_score < 0
THEN TERMINATE_AGENT

CORE is READ_ONLY forever

🟥 LAYER 12 — ROOT ZONE PROTECTION
RULE-110 — Root Read-Only
IF target_path == "D:\\SovereignCanvas\\arenaflows_v2_city\\" (Root Directory)
AND file.name NOT IN [
    ".gitignore",
    "requirements.txt",
    "requirements_conda.txt",
    "SOVEREIGN_V2_MANIFESTO.md",
    "replay_fast_core.cp313-win_amd64.pyd"
]
THEN HARD_BLOCK
AND REQUIRE "رسالة سيادية: Root Contaminated! Clean the root directory before adding new files."
