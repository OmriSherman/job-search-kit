# Job search kit

A small, personal job-search pipeline:

1. **Scan** LinkedIn, Indeed and Glassdoor with [JobSpy](https://github.com/speedyapply/JobSpy), filter out noise (wrong seniority, staffing agencies, wrong stack) and keyword-score the rest.
2. **Score** each job 1-5 against your own triage brief, using Claude Code headless (`claude -p`). Jobs that require a Master's/PhD as a hard minimum are ruled out; "preferred" degrees are not.
3. **Track** everything in a web dashboard: status (saved, applied, interviewing, offer...), notes, priority companies pinned on top, and an interview-prep panel.
4. **Refresh your CV** with the bundled Claude skill (`.claude/skills/cv-refresh`).

## Quickest start: let Claude set it up

Open [Claude Code](https://claude.com/claude-code) in this folder and say **"set me up"**. It asks whether your CV is up to date (and refreshes it if not), reads your CV, writes your config and brief for your role (developer, designer, PM, anything), runs the first scan and opens the dashboard. The steps it follows are in `AGENTS.md`.

## Manual setup

Needs Python 3.10+ and, for scoring, [Claude Code](https://claude.com/claude-code) on your PATH.

```powershell
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy config.example.json config.json
copy brief.example.md brief.md
```

Then edit:
- **`config.json`**: search terms, sites, locations, title/company/stack filters, the keywords that count toward the match score, and `priority` companies.
- **`brief.md`**: who you are and what a good job looks like. Claude reads it to score every job, so be concrete.

`config.json`, `brief.md`, your CV and everything in `results/` are git-ignored: they stay on your machine.

## Running a scan

```powershell
python search.py      # scrape + filter, writes results/jobs_<date>.csv and results/jobs_latest.json
python score_jobs.py  # AI fit 1-5 for new jobs, writes results/scores.json
```

A full scan takes several minutes (it is gentle with LinkedIn on purpose). Already-scored jobs are skipped, so re-running is cheap. `python search.py results/jobs_X.csv` rebuilds the JSON from an old CSV without scraping.

## The dashboard

```powershell
python -m http.server 8000
```

Open http://localhost:8000/dashboard/. It reads `results/jobs_latest.json`, `results/scores.json` and `config.json`; your statuses and notes are saved in the browser (localStorage).

Optional: put interview research in `results/prep.json` as `{"<job id>": {company, process, questions, brushUp, stories, askThem, sources}}` and a "Interview prep" button appears on that job. Asking Claude to "prep me for <job>" fills it in.

Want it on your phone too? Ask Claude Code to publish `dashboard/index.html` as a Claude artifact; then statuses sync through your claude.ai account (see `AGENTS.md`).

## Refreshing your CV

In Claude Code, from this folder: "refresh my CV" (attach the PDF or a Canva link). The `cv-refresh` skill keeps your design, leads with your current role, adds featured projects and keeps it to one page. Rules are in [`.claude/skills/cv-refresh/SKILL.md`](.claude/skills/cv-refresh/SKILL.md).

## Going further

[career-ops](https://github.com/career-ops-hq/career-ops) (MIT) pairs well with this: deep evaluations, tailored CV PDFs, outreach drafts. Install it on its own with `npx @santifer/career-ops init`; it is git-ignored here if you put it in `career-ops/`.

## Files

| Path | What |
|---|---|
| `search.py` | Scrape, filter, keyword-score; `_check()` self-test runs on every start |
| `score_jobs.py` | Claude fit scoring per job description |
| `build_scores.py` | Merges fit reviews into `results/scores.json` |
| `dashboard/index.html` | Single-file tracker, no build step |
| `.claude/skills/cv-refresh/` | CV skill |
| `AGENTS.md` | Instructions for AI agents working on this repo |
