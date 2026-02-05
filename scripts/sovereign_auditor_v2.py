import sqlite3
import pandas as pd
import os
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Sovereign.AuditorV2")

class SovereignAuditorV2:
    """
    🕵️‍♂️ Sovereign Auditor V2 (The High Inquisitor)
    -------------------------------------------
    Specifically designed for the ArenaFlows V10.0 architecture.
    Analyzes the Judicial Database and generates tactical reports.
    """

    def __init__(self, db_path=r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"):
        self.db_path = db_path

    def run_audit(self):
        if not os.path.exists(self.db_path):
            logger.error(f"❌ DB not found at {self.db_path}. Court records are missing.")
            return

        logger.info(f"🧐 Opening the Imperial Archives: {self.db_path}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            # Load basic session data
            sessions_df = pd.read_sql_query("SELECT * FROM sessions", conn)
            # Load individual judge votes
            votes_df = pd.read_sql_query("SELECT * FROM votes", conn)
            conn.close()
        except Exception as e:
            logger.error(f"❌ Failed to read court scrolls: {e}")
            return

        if sessions_df.empty:
            logger.warning("📜 The Archives are empty. No sessions recorded yet.")
            return

        # --- Tactical Analysis ---
        total_sessions = len(sessions_df)
        actions = sessions_df['final_action'].value_counts()
        
        # Performance Per Judge
        judge_stats = votes_df.groupby(['judge_name', 'direction']).size().unstack(fill_value=0)

        # Build Report
        report = f"""
# 📜 🏰 SOVEREIGN COURT AUDIT (V2) 🏰 📜
=========================================
📅 AUDIT DATE: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}
📂 DATABASE: {self.db_path}

## 💰 COURT ACTIVITY SUMMARY
---------------------------
🏛️ Total Court Sessions: {total_sessions}
📈 Long Orders Issued:  {actions.get('LONG', 0)}
📉 Short Orders Issued: {actions.get('SHORT', 0)}
🛡️ Veto/Wait Actions:   {actions.get('WAIT', 0) + actions.get('BLOCK', 0)}

## 👩‍⚖️ JUDICIAL PERFORMANCE (Intent Analysis)
------------------------------------------
| Judge Name | LONG | SHORT | WAIT | BLOCK | Support Rate |
|------------|------|-------|------|-------|--------------|
"""
        # Calculate support rates per judge
        for judge in votes_df['judge_name'].unique():
            j_votes = votes_df[votes_df['judge_name'] == judge]
            l = len(j_votes[j_votes['direction'] == 'LONG'])
            s = len(j_votes[j_votes['direction'] == 'SHORT'])
            w = len(j_votes[j_votes['direction'] == 'WAIT'])
            b = len(j_votes[j_votes['direction'] == 'BLOCK'])
            
            # Support Rate: How often the judge agreed with a non-wait decision
            active_decisions = l + s + b
            support_rate = (active_decisions / len(j_votes) * 100) if len(j_votes) > 0 else 0
            
            report += f"| {judge} | {l} | {s} | {w} | {b} | {support_rate:.1f}% |\n"

        report += """
---
## 🧠 THE AUDITOR'S VERDICT
"""
        # Auto-detect if court is too passive or too aggressive
        aggression_ratio = (actions.get('LONG', 0) + actions.get('SHORT', 0)) / total_sessions
        
        if aggression_ratio < 0.1:
            report += "⚠️ **CAUTION**: The Court is currently in an **Over-Protective Stance**.\n"
            report += "   Analysis: Very few trades are passing the filters. Capital is safe, but opportunities might be missed.\n"
        elif aggression_ratio > 0.4:
            report += "🔥 **WARNING**: The Court is in an **Aggressive Stance**.\n"
            report += "   Analysis: Many trades are being approved. Ensure the 'Executioner' logic is active to protect capital.\n"
        else:
            report += "⚖️ **STATUS**: The Court is in **Perfect Balance**.\n"
            report += "   Analysis: Selective trading detected. Quality is being prioritized over quantity.\n"

        # Save report
        report_path = r"D:\SovereignCanvas\arenaflows_v2_city\docs\REPORTS\SOVEREIGN_AUDIT_V2.md"
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report)
            
        print(report)
        logger.info(f"✅ Audit Complete. Report archived at: {report_path}")

if __name__ == "__main__":
    auditor = SovereignAuditorV2()
    auditor.run_audit()
