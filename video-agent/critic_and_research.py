import json
import os

REQUIRED_TRIGGERS = [
    ("hook", "Curiosity-gap opening question"),
    ("metaphor", "0-to-60+ real-world visual analogy"),
    ("row_trace", "Live row-by-row failure vs. success tracing"),
    ("ai_audit", "Then vs. Now AI hallucination check"),
    ("terminal", "Live self-typing SQL/Python solution")
]

def audit_and_upgrade_plan(plan_path):
    with open(plan_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    scene_types = [s.get("visual_type") for s in plan.get("scenes", [])]
    score = 0
    report = []

    for key, desc in REQUIRED_TRIGGERS:
        if key in scene_types:
            score += 2
            report.append(f"[PASS] {desc}")
        else:
            report.append(f"[WARN] Missing {desc} ({key})")

    # Auto-inject a memory-anchor summary if missing
    if "cheat_sheet" not in scene_types:
        plan["scenes"].append({
            "id": "99_memory_stamp",
            "visual_type": "cheat_sheet",
            "kicker": "PERMANENT MEMORY STAMP",
            "headline": "Save This 3-Second Rule Forever",
            "narration": "Lock this into memory forever: ROW_NUMBER ignores ties. RANK skips numbers after a tie. DENSE_RANK keeps ties equal with zero gaps. Save this card before your next interview.",
            "short_include": True
        })
        report.append("[AUTO-UPGRADED] Injected Permanent Memory Stamp cheat sheet.")

    plan["quality_score"] = f"{score}/10"
    with open(plan_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)

    print("=== SELF-CRITIC AGENT AUDIT REPORT ===", flush=True)
    for line in report:
        print(line, flush=True)
    print(f"Final Retention Score: {score}/10", flush=True)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    audit_and_upgrade_plan(os.path.join(base_dir, "episode_plan.json"))
