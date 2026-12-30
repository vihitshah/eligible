# F-1 Internship Copilot — Deep Dive

Working names (availability unchecked): **Eligible**, **CPT Compass**, **FirstYearFit**
Status: candidate quarter-long project; BruinPlan parked.

## 1. Pitch

An eligibility-first opportunity copilot for F-1 freshmen/sophomores with a
built-in, verified catalog of internships **and** educational/early-insight
programs (Jane Street FTTP-style), each with a direct official link. Paste a
posting — or pick one from the catalog — and get **eligible / ineligible /
unclear — with the exact evidence quoted** — across graduation window, class
year, degree level, sponsorship/CPT/citizenship language, whether CPT is even
required, and program dates vs. the UCLA calendar. Then fit scoring against
the student's projects, an application packet, and a deadline/status tracker.

The enemy is not typing speed. It is spending hours on roles a freshman on
F-1 was never eligible for, and misreading ambiguous work-authorization
language in either direction.

## 2. Why Vihit, why now

- Lived problem: UCLA CS freshman, class of 2030, Indian citizen on F-1,
  applying for Summer 2027 roles where most postings target 2028–2029 grads
  and authorization language is ambiguous.
- Unfair advantages: Gmail-MCP (agent/tooling), ToxiChecker (ML), MCP +
  Responsible AI certifications, real application packets already drafted.
- Immediate dogfooding: every posting he evaluates this quarter is a test case.
- Peers with the same problem are reachable: UCLA international freshmen.

## 3. Competitors and wedge

- **Simplify:** autofill extension, tracker with Gmail status matching, job
  matches, paid AI tailoring and Autopilot auto-submit; huge student lists.
  Optimizes application volume/speed.
- **Jobright:** AI match scoring, tracker, autofill, auto-apply agent.
  Optimizes fit scoring across all job seekers.
- **Interstride:** international-student platform; H-1B sponsorship history,
  visa-type filters including CPT/OPT-eligible role filters, immigration
  resources. Optimizes employer sponsorship history.
- **Handshake:** university job board with visa-status filtering.

Wedge: none of these centers on *posting-level eligibility reasoning for
F-1 underclassmen* — graduation-window math, CPT-vs-sponsorship language
disambiguation, UCLA finals/cohort date conflicts, and an evidence-quoted
verdict with an explicit "unclear, ask the recruiter" state. This tool is
deliberately anti-volume: fewer, correct applications. No auto-submit, ever.

## 4. Users and scope

V1 user: UCLA F-1 CS/engineering freshmen and sophomores hunting summer
internships. Profile: school, major, graduation term, class standing,
visa type, CPT timing, location preferences, projects/skills, resume bullets.

V1 features:
1. **Built-in opportunity catalog:** curated, direct official links to
   internships and non-internship programs, filterable by type, class year,
   deadline, location, and authorization requirement. "All internships" is
   not honestly promiseable; the catalog aims for comprehensive coverage of
   underclassmen-relevant tech/quant/finance programs plus broad internship
   feeds, with a visible last-verified date on every entry.
2. **Posting intake:** paste text or URL; later, watchlist import from public
   Greenhouse/Lever/Ashby job-board JSON APIs for chosen companies.
3. **Structured extraction with evidence spans:** company, role, term, dates,
   location, deadline, graduation window, class year, degree level, majors,
   work-authorization language, required documents. Every field links to the
   quoted text it came from; missing = "not stated," never guessed.
4. **Eligibility engine (deterministic rules over extracted fields):**
   - Hard ineligible: citizenship/clearance required, graduation window
     excludes the student, degree level mismatch, explicit no-CPT/no-F-1.
   - Likely eligible: all stated constraints satisfied.
   - Unclear: ambiguous sponsorship language, unstated graduation window,
     dates that may conflict. Output includes the exact question to ask.
   - Timing flags: start date before UCLA finals end, CPT authorization lead
     time, cohort choices.
5. **Fit scoring:** embeddings match between posting requirements and the
   student's projects/skills, with matched/missing evidence shown.
6. **Application packet:** tailored bullets and short answers drafted from
   the student's own material, human-reviewed before use.
7. **Tracker:** status pipeline, deadline priority queue, reminders;
   optional Gmail status detection (interview/rejection/offer) with consent.

Out of scope: auto-applying, LinkedIn scraping, legal/immigration advice,
salary negotiation, non-US roles in v1 (India roles are a later module),
guaranteeing eligibility.

### 4.1 Opportunity catalog: internships + educational programs

Opportunity types (first-class, not an afterthought):
- **Internship** — paid summer/off-season roles (CPT usually required for F-1).
- **Early-insight / educational program** — Jane Street FTTP, Discover
  Citadel, Optiver FutureFocus, Goldman Possibilities, Citi Freshman
  Discovery, JPMorganChase Freshman Focus, Bloomberg First-Year Insights,
  Bain Consulting Kickstart, Deloitte Discovery, NVIDIA Ignite-style summits.
  Short, often travel-covered, frequently open to freshmen, and often not
  employment — so CPT may not be required. The catalog records this
  explicitly per program instead of assuming.
- **Fellowship / externship / research / open-source** — GSoC, MLT Career
  Prep, university research programs, professor outreach targets.
- **Hackathon / competition** — later module.

Every catalog entry carries: official application link, program type,
organization, class years, graduation window, deadline + timezone, program
dates, location/format, paid/unpaid/travel-covered, authorization
requirement (`cpt_required` / `no_cpt_educational` / `unclear` /
`citizenship_required`), eligibility evidence quote, source, and
last-verified timestamp. Stale entries are visibly marked, never silently
trusted — programs die quietly (Meta University ended in 2025; Google STEP
and UberSTAR had no 2027 postings), so freshness is a feature.

Catalog ingestion, in order:
1. **Hand-curated seed registry** of underclassmen programs (the moat is
   verification, not volume), each entry checked against the official page.
2. **Public ATS APIs** (Greenhouse/Lever/Ashby) for watchlist companies.
3. **Community lists as discovery only** (Simplify/Pitt CSC Summer 2027 list,
   underclassmen lists): candidates enter a review queue and are verified
   against the official posting before appearing as catalog entries.
4. **Link-health + deadline watcher:** scheduled checks flag dead links,
   moved deadlines, and closed applications; changes surface in the tracker.

Filters that matter for this user: "open to freshmen," "no CPT needed,"
"deadline in next 30 days," "F-1 likely eligible," "travel covered,"
"quant/tech/finance/consulting."

## 5. The hard parts (where the learning is)

### 5.1 Work-authorization language is genuinely ambiguous
- "Must be authorized to work in the US" — CPT may satisfy this for the
  internship itself.
- "We do not sponsor visas" — often about H-1B; CPT is authorized by the
  university, not sponsored by the employer, but some employers mean no
  CPT paperwork either. Verdict: unclear, ask.
- "Must have permanent work authorization / US citizenship / clearance" —
  hard ineligible.
- "Will you now or in the future require sponsorship?" — a form question
  whose correct answer depends on the role and the student's plans; the tool
  explains the nuance and recommends disclosing F-1/CPT to the recruiter,
  rather than auto-answering.
The taxonomy + evidence quotes are the product. A confident wrong answer is
worse than an honest "unclear."

### 5.2 CPT rules are school-specific and currently unsettled
UCLA Dashew materials describe CPT as requiring one full academic year in
valid F-1 status, cooperative agreement, internship-course enrollment, and
I-20 authorization before starting; 2026 SEVP guidance and litigation have
made course-credit CPT contested, and Samueli's ENGR 95/195 route resumed
for Winter 2027 per earlier research. Therefore: rules are versioned,
date-stamped data with sources; every CPT verdict says "confirm with
Dashew/DSO"; the tool never presents itself as legal advice.

### 5.3 Extraction must abstain
Postings omit deadlines, bury graduation windows, and use euphemisms.
Extraction is evaluated on evidence-span accuracy and abstention quality,
not just field accuracy. Low-confidence fields surface for user correction,
and corrections become new eval cases.

## 6. Architecture

- **Frontend:** Next.js + TypeScript — intake, verdict card with evidence,
  tracker board, deadline queue.
- **Backend:** Python + FastAPI. OOP models: `StudentProfile`, `Posting`,
  `EligibilityVerdict`, `Application`, `Deadline`.
- **Extraction:** LLM structured output with evidence spans + confidence;
  deterministic parsers for ATS JSON (Greenhouse/Lever/Ashby public APIs).
- **Rules engine:** pure Python, unit-tested; same "deterministic decides,
  AI explains" principle as BruinPlan. LLM drafts packets/explanations only.
- **Matching:** embeddings over posting requirements vs. project/skill bank.
- **DB:** Postgres + pgvector. Resume/profile data encrypted at rest,
  export/delete controls, Gmail access opt-in and read-only.
- **Agent layer (later):** Gmail status watcher via MCP-style tools,
  human approval for any outbound message.

## 7. DSA mapping

- Hash maps/sets: dedupe postings, skill matching, tracker state.
- Priority queue/heap: deadline and follow-up scheduling.
- Graphs: application pipeline state machine; requirement-to-evidence links.
- Sorting/ranking: fit score with tie-breakers; top-k shortlists.
- String algorithms: evidence-span alignment, fuzzy company/role dedupe.
- Complexity: extraction cost per posting; caching by posting hash.

## 8. Evals and quality bar

- **Golden set:** 50 real postings hand-labeled for eligibility fields and
  verdicts (seeded from Vihit's own Summer 2027 search: CrowdStrike, Ramp,
  Jane Street, Microsoft Explore, Two Sigma, plus known ineligible roles).
- Metrics: extraction field accuracy, evidence-span correctness,
  hard-ineligible precision/recall (false "eligible" is the costly error),
  abstention rate on ambiguous language, verdict agreement with labels.
- **User testing:** 5 UCLA international freshmen evaluate 5 postings each;
  measure time saved and verdict trust vs. doing it manually.
- Success: false-eligible rate near zero on the golden set; users say they
  would skip/apply based on the verdict + evidence.

## 9. Ten-week roadmap (4–6 hrs/week)

1. Label 20 postings; profile + posting schemas; rules taxonomy v1.
2. Extraction pipeline with evidence spans; eval harness on golden set.
3. Eligibility engine + verdict explanations; CLI prototype.
4. Fit scoring with embeddings; shortlist ranking.
5. Web UI: intake, verdict card, tracker.
6. Deadline priority queue + reminders; watchlist import via ATS APIs.
7. Application packet drafting from student's material.
8. Gmail status detection (opt-in) via MCP-style tools.
9. User testing with 5 international freshmen; fixes; eval report.
10. Deploy, README with eval results, demo video, write-up.

Decision gates: Week 2 extraction accuracy (pivot to human-in-the-loop
correction UI if weak); Week 5 user test (cut tracker if verdict is the
only valued feature).

## 10. Risks

- **Immigration-rule risk:** versioned sourced rules, disclaimers, DSO
  confirmation prompts; never auto-answer sponsorship questions.
- **Privacy:** resume/Gmail are sensitive; opt-in, read-only, export/delete,
  no training on user data, minimal retention.
- **Data sourcing:** paste-first; public ATS APIs for watchlists; respect
  terms/rate limits; no LinkedIn scraping; postings go stale — show
  fetched-at timestamps.
- **Crowded category:** wedge is eligibility reasoning, not autofill/volume;
  if users only want tracking, Simplify already wins.
- **Extraction errors:** evidence spans, confidence, abstention, correction UI.

## 11. First three tasks

1. Hand-label 20 postings Vihit has already evaluated, with verdicts + evidence.
2. Write the work-authorization language taxonomy with example quotes.
3. Define profile/posting schemas and the verdict JSON contract.
