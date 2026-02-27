import os
import json
from datetime import datetime
from typing import Any, Dict, Optional

class GeneticSequencer:
    """
    🧬 نظام التسلسل الجيني السيادي (Sovereign Genetic Sequencer)
    المسؤول عن تحويل نبضات النظام إلى كروموسومات توثق تاريخه الجيني.
    """
    def __init__(self, dna_dir: str = "data/DNA"):
        self.dna_dir = dna_dir
        self.index_path = os.path.join(dna_dir, "genome_index.json")
        self._ensure_dir()
        self.index = self._load_index()

    def _ensure_dir(self):
        if not os.path.exists(self.dna_dir):
            os.makedirs(self.dna_dir, exist_ok=True)

    def _load_index(self) -> Dict:
        if os.path.exists(self.index_path):
            with open(self.index_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"chromosomes": [], "stats": {"total_mutations": 0, "total_decisions": 0}}

    def _save_index(self):
        with open(self.index_path, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, indent=4, ensure_ascii=False)

    def sequence(self, event_type: str, payload: Dict[str, Any], meta: Optional[Dict] = None):
        """
        تحويل حدث إلى كروموسوم وحفظه.
        Types: BIRTH, MUTATION, DECISION, TRAUMA
        """
        timestamp = datetime.now().isoformat()
        short_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        chr_id = f"chr_{short_ts}_{event_type}"
        file_path = os.path.join(self.dna_dir, f"{chr_id}.md")

        # بناء محتوى الكروموسوم (Markdown)
        content = f"""# 🧬 Chromosome: {event_type}
**ID:** `{chr_id}`
**Timestamp:** `{timestamp}`
---

## 📊 System State Snapshot
{self._format_payload(payload)}

## 📑 Metadata
{self._format_payload(meta or {})}

---
*Sovereign Genetic Memory System*
"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        # تحديث الفهرس
        self.index["chromosomes"].append({
            "id": chr_id,
            "type": event_type,
            "timestamp": timestamp,
            "path": f"data/DNA/{chr_id}.md"
        })
        
        if event_type == "MUTATION": self.index["stats"]["total_mutations"] += 1
        elif event_type == "DECISION": self.index["stats"]["total_decisions"] += 1
        
        self._save_index()
        return chr_id

    def _format_payload(self, data: Any) -> str:
        if not data: return "*No data provided*"
        if isinstance(data, dict):
            lines = []
            for k, v in data.items():
                lines.append(f"- **{k}:** `{v}`")
            return "\n".join(lines)
        return str(data)

# Instance global
sequencer = GeneticSequencer()
