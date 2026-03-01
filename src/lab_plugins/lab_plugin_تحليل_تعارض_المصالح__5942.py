import os
import re
from datetime import datetime

def run_forensic(context: dict) -> dict:
    """
    🏛️ تحليل التعارضات بين القضاة والمحكمة Veto Rate.

    هذه الأداة تقوم بتحليل سجلات اللوج لتحديد حالات التعارض بين قرارات القضاة وقرارات المحكمة.
    """

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    log_path = os.path.join(project_root, "logs/reign_v4_live_flashback.log")

    conflicts = []
    with open(log_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    for line in lines:
        # Extract relevant information using regex
        match = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \| (Judge_\w+) \| (INFO|WARNING) \| (.+)', line)
        if match:
            timestamp, judge_name, log_level, message = match.groups()
            
            # Convert timestamp to datetime
            dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S,%f')
            
            # Check for veto or conflict messages
            if "Veto" in message or "Conflict" in message:
                conflicts.append({
                    'timestamp': dt,
                    'judge_name': judge_name,
                    'message': message
                })

    # Calculate Veto Rate
    total_judges = len(set([conflict['judge_name'] for conflict in conflicts]))
    veto_rate = len(conflicts) / total_judges if total_judges > 0 else 0

    result = {
        "conflicts": conflicts,
        "veto_rate": veto_rate
    }

    return result