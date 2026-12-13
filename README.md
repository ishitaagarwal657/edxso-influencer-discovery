# EDXSO School Influencer Discovery Tool

**AI Intern Assignment MVP** — Discover relevant people in the school education ecosystem starting from a search phrase.

![Status](https://img.shields.io/badge/status-MVP-brightgreen)
![Data](https://img.shields.io/badge/data-Test%20Dataset-orange)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-ff4b4b)

---

## Problem Statement

Finding the right people in the K-12 school ecosystem (consultants, former principals, directors, owners, trustees, edu-entrepreneurs, multi-school professionals) is currently manual and time-consuming.

This tool reduces that effort by:

1. Accepting a **search phrase** (demo: `"K12 B2B Sales"`)
2. Discovering **recent LinkedIn posts** on that topic
3. Extracting **everyone who commented**
4. Running **AI analysis + ranking** by professional context
5. Exporting results with full **post → commenter traceability**

---

## ⚠️ Important: Data Access Constraint

LinkedIn does **not** provide a public self-serve API for:
- Phrase-based post search across the network
- Reading comments on arbitrary third-party posts

Official Comments / Posts / Social Metadata APIs are restricted to organisation pages you administer or to approved partner programmes.

**This MVP therefore ships with a clearly labelled synthetic test dataset** that fully exercises the required workflow and output shape.

**Compliant production paths:**
- Licensed / authorised third-party data provider
- User-supplied post URLs + official Comments API (where permitted)
- Manual export + upload
- LinkedIn partner API access (if granted)

No unauthorised scraping, CAPTCHA bypass, or ToS violation is used or recommended.

---

## Quick Start

```bash
# 1. Clone
git clone <your-repo-url>
cd edxso-influencer-discovery

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Workflow (6 Stages)

| Stage | What happens |
|-------|--------------|
| **1. Phrase Input** | Accept any phrase via UI (default `"K12 B2B Sales"`) |
| **2. Post Discovery** | Surface 5 recent posts with URL, author, date, snippet |
| **3. Commenter Extraction** | De-duplicated profile links + post-to-commenter map |
| **4. AI Analysis & Ranking** | Role, organisation, location, indicators, relevance score + explanation |
| **5. Results & Export** | Ranked table + CSV / JSON download |
| **Dashboard** | Priority distribution, indicator frequency, score & location charts |

---

## Ranking Methodology

Documented in `src/ranking.py` and inside the app (Technical Note).

**Scoring (0–100):**
- **Role Relevance (0–40)** — Principal, Director, Trustee, Owner, Founder, Consultant…
- **Indicator Strength (0–30)** — consultant, former principal, works with multiple schools, edu-entrepreneur, trustee…
- **Engagement Depth (0–15)** — number of relevant posts commented on
- **Contextual Signals (0–15)** — domain keywords, India location, multi-school language

Explanations are generated from the contributing factors so every score is auditable.

**Production upgrade:** sentence-transformer embeddings + LLM persona classification.

---

## Project Structure

```
edxso-influencer-discovery/
├── app.py                 # Streamlit application (full UI)
├── requirements.txt
├── README.md
├── data/
│   └── test_dataset.json  # Clearly labelled test data
├── src/
│   └── ranking.py         # AI analysis & ranking engine
├── docs/
│   └── TECHNICAL_NOTE.md  # Architecture, limitations, setup
└── assets/                # (optional screenshots / logo)
```

---

## Export Schema

CSV / JSON contain:

- Rank, name, profile URL
- Current role, organisation, location, headline
- Persona indicators
- Relevance score + priority + score breakdown
- Explanation
- Posts commented on (traceability)
- Sample comment
- Search phrase + generation timestamp

---

## Extra Features

- Multi-stage guided navigation
- Filters: minimum score, priority, persona indicators
- Interactive dashboard
- One-click CSV & JSON export
- Sample outreach angle for the top match
- Full post → commenter traceability matrix
- In-app Technical Note
- Clear data-source labelling on every screen

---

## Target Personas (EDXSO)

- School & education consultants / advisors
- Former Principals, School Directors, Owners, Trustees
- Education entrepreneurs & school-network professionals
- Professionals who work with multiple schools
- People with relationships to school decision-makers

---

## Demo Script (5–10 min)

1. Open the app → show Phrase Input → keep or change `"K12 B2B Sales"`
2. Post Discovery → walk through 5 posts (URL, author, date, snippet)
3. Commenter Extraction → show de-duplicated list + traceability expanders
4. AI Analysis & Ranking → highlight High-priority profiles, score breakdown, explanations
5. Results & Export → download CSV/JSON, show sample outreach
6. Dashboard + Technical Note → architecture, ranking logic, data constraints

---

## Limitations

- Uses labelled test data only (no live LinkedIn access)
- Ranking is deterministic and explainable (not a trained model in MVP)
- Personal data: only fields required for ranking/outreach are stored; production must follow applicable data-protection rules

---

## License

Built for the EDXSO AI Intern Assignment. Use and extend freely for evaluation and learning purposes.

---

**Built for EDXSO** · Reducing manual effort in school-ecosystem influencer discovery.
