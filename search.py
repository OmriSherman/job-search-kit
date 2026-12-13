"""Job search: JobSpy scrape -> filter -> score -> CSV. Run: python search.py  (settings: config.json)"""
import hashlib
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd
from jobspy import scrape_jobs

ROOT = Path(__file__).parent
CFG = json.loads(((ROOT / "config.json") if (ROOT / "config.json").exists() else (ROOT / "config.example.json"))
                 .read_text(encoding="utf-8"))
TERMS, SITES, RUNS = CFG["terms"], CFG["sites"], CFG["runs"]
BAD_TITLE = re.compile(CFG["bad_title"], re.I)
BAD_COMPANY = re.compile(CFG["bad_company"], re.I)
BAD_DESC = re.compile(CFG["bad_description"], re.I)
WANTED = CFG["wanted"]  # +1 each if present in description
OUR_STACK = re.compile(CFG["our_stack"], re.I)
OTHER_STACK = re.compile(CFG["other_stack"], re.I)


def scrape_one(term, site, run):
    for attempt in range(3):
        try:
            return scrape_jobs(site_name=[site], search_term=term, country_indeed=CFG["country_indeed"], hours_old=CFG["hours_old"],
                               results_wanted=CFG["results_wanted"], fetch_description=True, verbose=0, **run)
        except Exception as e:  # 429s and unsupported-country errors land here
            print(f"  ! {site} '{term}' {run['location']}: {str(e)[:120]}")
            if "429" not in str(e):
                return None
            time.sleep(60 * (attempt + 1))
    return None


def keep(row):
    desc = str(row.get("description") or "")
    if BAD_TITLE.search(str(row["title"])):
        return False
    if BAD_COMPANY.search(str(row["company"])) or BAD_DESC.search(desc):
        return False
    if CFG["other_stack"] and OTHER_STACK.search(desc) and not OUR_STACK.search(desc):  # "" disables
        return False
    return True


def needs_grad_degree(desc):
    """True only if the *required* section asks for MSc/PhD with no bachelor's/equivalent alternative.
    'Preferred: Master's or PhD' (e.g. Google) does not count."""
    # ponytail: regex section split, misses oddly formatted posts; Claude scoring also checks this via _brief.md
    m = re.search(r"(minimum qualifications|requirements|what we need|you have|qualifications)(.*?)"
                  r"(preferred|advantage|nice to have|bonus|plus:|$)", desc, re.I | re.S)
    req = m.group(2) if m else ""
    return bool(re.search(r"\bmaster'?s?\s+(degree|of|in)\b|\bm\.?sc\b|\bph\.?d\b", req, re.I)) and not re.search(r"bachelor|b\.?sc|equivalent", req, re.I)


def matched(desc):
    return [k for k, p in WANTED.items() if re.search(p, str(desc or ""), re.I)]


def score(desc):
    return len(matched(desc))


def job_id(url):
    return hashlib.sha1(str(url).strip().rstrip("/").lower().encode()).hexdigest()[:16]


def write_json(df):
    """results/jobs_latest.json for the dashboard; results/seen.json keeps each job's first_seen date."""
    res = ROOT / "results"
    seen_path = res / "seen.json"
    seen = json.loads(seen_path.read_text()) if seen_path.exists() else {}
    today, rows = str(date.today()), []
    for r in df.to_dict("records"):
        jid = job_id(r["job_url"])
        seen.setdefault(jid, today)
        if isinstance(r.get("description"), str) and r["description"].strip():
            (res / "descriptions").mkdir(exist_ok=True)
            (res / "descriptions" / f"{jid}.txt").write_text(r["description"], encoding="utf-8")
        num = lambda k: None if pd.isna(r.get(k)) else float(r[k])
        d = pd.to_datetime(r.get("date_posted"), errors="coerce")
        m = r.get("matched")
        rows.append(dict(id=jid, title=r["title"], company=r["company"], location=r["location"],
                         is_remote=bool(r["is_remote"]) if not pd.isna(r.get("is_remote")) else None,
                         date_posted=None if pd.isna(d) else d.strftime("%Y-%m-%d"), site=r["site"],
                         job_url=r["job_url"], score=int(r["score"]), min_amount=num("min_amount"),
                         max_amount=num("max_amount"), currency=None if pd.isna(r.get("currency")) else r["currency"],
                         matched=m.split(";") if isinstance(m, str) and m else [], first_seen=seen[jid]))
    seen_path.write_text(json.dumps(seen, indent=0))
    (res / "jobs_latest.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return rows


def main():
    frames = []
    for run in RUNS:
        for term in TERMS:
            for site in SITES:
                df = scrape_one(term, site, run)
                print(f"{site:9} {term:32} {run['location']:17} -> {0 if df is None else len(df)}")
                if df is not None and len(df):
                    frames.append(df)
                time.sleep(5 if site == "linkedin" else 1)  # ponytail: fixed delay, be gentle with LinkedIn
    raw = pd.concat(frames, ignore_index=True)
    df = raw.drop_duplicates("job_url")
    df = df.assign(_k=df["company"].str.lower().str.strip() + "|" + df["title"].str.lower().str.strip())
    df = df.drop_duplicates("_k")
    df = df[df.apply(keep, axis=1)].copy()
    df["matched"] = df["description"].map(lambda d: ";".join(matched(d)))
    df["score"] = df["matched"].map(lambda m: len(m.split(";")) if m else 0)
    df = df.sort_values(["score", "date_posted"], ascending=False)
    cols = ["score", "title", "company", "location", "is_remote", "date_posted", "site", "job_url", "matched"]
    cols += [c for c in ["min_amount", "max_amount", "currency", "interval"] if c in df and df[c].notna().any()]
    out = ROOT / "results" / f"jobs_{date.today()}.csv"
    out.parent.mkdir(exist_ok=True)
    df[cols].to_csv(out, index=False, encoding="utf-8-sig")
    write_json(df)
    print(f"\nraw={len(raw)} after_dedupe_and_filters={len(df)} -> {out}")
    print(df[["title", "company", "location", "score", "job_url"]].head(20).to_string(index=False))


def _check():
    assert not keep({"title": "Team Lead Fullstack", "company": "X", "description": "react"})
    assert not keep({"title": "Fullstack Dev", "company": "Acme Staffing", "description": "react"})
    assert not keep({"title": "Fullstack Dev", "company": "X", "description": "C# .NET Angular"})
    assert keep({"title": "Fullstack Dev", "company": "X", "description": "Angular and Node.js"})
    google = "Minimum qualifications: Bachelor's degree or equivalent practical experience. Preferred qualifications: Master's degree or PhD"
    assert not needs_grad_degree(google)
    assert not needs_grad_degree("Requirements: Bachelor's. You'll balance metadata across master cells")
    assert not needs_grad_degree("Requirements: Bachelor's. Roll out sharded YTsaurus masters in clusters")
    assert needs_grad_degree("Requirements: M.Sc. or PhD in Computer Science, React. Advantages: Go")
    assert score("TypeScript, React, Next.js, Node.js, React Native, PostgreSQL, LLM") == 7


if __name__ == "__main__":
    _check()
    if len(sys.argv) > 1:  # rebuild JSON from an existing CSV without scraping: search.py results/jobs_X.csv
        df = pd.read_csv(sys.argv[1])
        print(len(write_json(df[~df["title"].str.contains(BAD_TITLE)])), "jobs ->  results/jobs_latest.json")
    else:
        main()
