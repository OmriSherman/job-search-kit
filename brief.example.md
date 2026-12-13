# <Your name> — Triage Brief

Copy to `brief.md` and fill in. `score_jobs.py` sends this whole file to Claude with every job, so keep it short and concrete.

## Identity
<Title>, <N>+ yrs (<current company> since <year>, <previous companies>). <City, country>. <Work authorization>. <Languages>.

## Target Archetypes
| # | Archetype | What they buy (your proof) |
|---|-----------|----------------------------|
| 1 | **Full Stack Engineer (TS/React/Node), mid-senior** | <what you shipped at your current job> |
| 2 | **Frontend Engineer (React/Next.js)** | <proof> |
| 3 | **Mobile / React Native Engineer** | <proof> |

Analog titles that count as hits: Software Engineer (web/product), Product Engineer, ...

## Proof Points
- <Current role: what you ship, for how many users>
- <Side project: what it is, stack, live link>

## Location Scoring
- Remote from <country> → 5.0
- Hybrid in <your metro area> → 5.0
- Hybrid/on-site within commuting range → 4.0
- Far from home → 2.5
- Requires relocation abroad → 1.0

## Hard DQ Criteria — instant FAIL (≤ 2.5)
- Not a software development role (analyst, technician, DevOps/SRE-only, sales/presales)
- People-management role (team lead, manager, head, director, VP)
- Placement / staffing / outsourcing firm as employer
- Primary stack outside your skills
- Requires 10+ years or Principal level

## Education rule
<Your degree status.>
- Master's or PhD as a MINIMUM requirement, with no "or equivalent practical experience" alternative → fit 1, reason "Requires Master's/PhD".
- Bachelor's required with no equivalent-experience alternative → lower fit by 1 and say so in the reason.
- Master's/PhD only "preferred", or "Bachelor's or equivalent practical experience" → no change.
- "Software Engineer III" (Google etc.) is a seniority level, not a degree.

## Soft Red Flags (−0.5 each)
- Asks 7+ years, or titled Staff
- Backend-only in a language you don't use
- Fixed-term contract

## Quick Scoring Guide
≥ 3.5 PASS, 3.0–3.4 MARGINAL, < 3.0 FAIL.

## Priority companies
Also listed in `config.json` → `priority` (the dashboard pins them). Do not inflate their fit here.
