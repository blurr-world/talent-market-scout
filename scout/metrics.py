from collections import Counter
from datetime import datetime, timezone
from statistics import median, quantiles
import re
import math

ALIASES = {
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "js": "javascript",
    "py": "python",
    "ms excel": "excel",
    "amazon web services": "aws",
    "node.js": "nodejs",
}


def normalize(skill):
    skill = re.sub(r"\s+", " ", skill.strip().lower())
    return ALIASES.get(skill, skill)


def confidence(n):
    if n >= 50:
        return "High"
    elif n >= 15:
        return "Medium"
    return "Low"


def summarize(rows, assessed):

    relevant = [p for p in rows if assessed.get(p["id"], {}).get("relevant")]

    skills = Counter()
    employers = Counter()
    salaries = []

    recent = 0
    dated = 0

    for p in relevant:

        # Count each skill only once per posting.
        skills.update({normalize(s) for s in assessed[p["id"]]["skills"] if s.strip()})

        # Count employers.
        if p["employer"]:
            employers[p["employer"].strip().casefold()] += 1

        # Calculate posting recency.
        try:
            date = datetime.fromisoformat(p["created"].replace("Z", "+00:00"))

            age = (datetime.now(timezone.utc) - date).total_seconds() / 86400

            dated += 1
            recent += int(0 <= age <= 7)

        except (TypeError, ValueError, AttributeError):
            pass

        # Exclude predicted and unknown salaries.
        if str(p.get("salary_is_predicted")).lower() not in ("0", "false"):
            continue

        a = p.get("salary_min")
        b = p.get("salary_max")

        # Validate salary ranges.
        if (
            all(
                isinstance(x, (float, int))
                and not isinstance(x, bool)
                and math.isfinite(x)
                and x > 0
                for x in (a, b)
            )
            and a <= b
        ):

            salaries.append((a + b) / 2)

    n = len(relevant)

    q = quantiles(salaries, n=4, method="inclusive") if len(salaries) >= 2 else None

    return {
        "relevant": n,
        "fetched": len(rows),
        "assessed": len(assessed),
        "recent_7d": recent,
        "dated": dated,
        "employers": employers.most_common(5),
        "skills": skills.most_common(10),
        "salary_n": len(salaries),
        "salary_coverage": (round(100 * len(salaries) / n, 1) if n else None),
        "median": round(median(salaries)) if salaries else None,
        "q1": round(q[0]) if q else None,
        "q3": round(q[2]) if q else None,
        "evidence_ids": [p["id"] for p in relevant],
    }
