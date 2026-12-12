import json
from pathlib import Path


def markdown(brief):

    lines = ["# Talent Market Brief", "", brief["summary"], "", "## Insights"]

    for i in brief["insights"]:
        lines.append(
            f"- **{i['confidence']} "
            f"({i['evidence_count']} postings):** "
            f"{i['finding']}"
        )

    lines.extend(
        [
            "",
            "## Recommendations",
            f"- Title: {brief['suggested_title']}",
            f"- Salary: {brief['salary_band']}",
            f"- Skills: {', '.join(brief['top_skills']) or 'Insufficient evidence'}",
            "",
            "## Hiring Outlook",
            f"**{brief['outlook']}** — {brief['outlook_reason']}",
            "",
            "## Run Notes",
        ]
    )

    lines.extend("- " + note for note in brief["run_notes"])

    return "\n".join(lines) + "\n"


def evidence(state):

    return {
        "metrics": state.get("metrics", {}),
        "questions": state.get("questions", []),
        "search_plan": state.get("plan", {}),
        "query_history": state.get("query_history", []),
        "postings": [
            {
                **{k: v for k, v in p.items() if k != "description"},
                "analysis": state.get("assessed", {}).get(p["id"]),
            }
            for p in state.get("postings", [])
        ],
    }


def save(state, folder):

    path = Path(folder)
    path.mkdir(parents=True, exist_ok=True)

    (path / "brief.json").write_text(
        json.dumps(state["brief"], indent=2, ensure_ascii=False), encoding="utf-8"
    )

    (path / "brief.md").write_text(markdown(state["brief"]), encoding="utf-8")

    (path / "evidence.json").write_text(
        json.dumps(evidence(state), indent=2, ensure_ascii=False), encoding="utf-8"
    )
