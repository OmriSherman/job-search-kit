"""Merge fit reviews into results/scores.json: [{id, fit, reason, matched}] for every job in jobs_latest.json."""
import json
from pathlib import Path

import search

RES = Path(__file__).parent / "results"
reviews = json.loads((RES / "fit_reviews.json").read_text(encoding="utf-8"))
out = []
for j in json.loads((RES / "jobs_latest.json").read_text(encoding="utf-8")):
    f = RES / "descriptions" / f"{j['id']}.txt"
    desc = f.read_text(encoding="utf-8") if f.exists() else None
    fit, reason = reviews.get(j["id"], [None, "No description yet" if desc is None else "Not scored yet"])
    out.append(dict(id=j["id"], fit=fit, reason=reason, matched=search.matched(desc) if desc else []))
(RES / "scores.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(sum(o["fit"] is not None for o in out), "scored of", len(out))
