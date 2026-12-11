# Technical Note — EDXSO School Influencer Discovery Tool

## 1. Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI (app.py)                    │
│  Phrase Input → Posts → Commenters → Ranking → Export       │
└────────────────────────────┬────────────────────────────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
              ▼                             ▼
     data/test_dataset.json          src/ranking.py
     (clearly labelled               (multi-factor
      test data)                      scorer + explanations)
```

- **Frontend / Orchestration**: Streamlit single-page multi-stage app
- **Data Layer**: JSON file (swap-able for API / provider in production)
- **Intelligence Layer**: Deterministic, fully explainable ranking engine
- **Export**: Pandas → CSV + structured JSON with provenance

## 2. Data Retrieval Approach

### Constraint
LinkedIn’s official Marketing / Community Management APIs do not expose:
- Global phrase-based post search
- Comment retrieval on arbitrary member posts

for ordinary developer applications. Access is limited to pages the member administers or to restricted partner permissions.

### MVP Choice
A **clearly labelled synthetic but realistic test dataset** (`data/test_dataset.json`) containing:
- 5 posts themed around “K12 B2B Sales”
- 15 unique commenters with rich professional attributes
- Explicit post → commenter links

Every screen of the application displays the data-source notice.

### Production Paths (compliant)
1. Contract with a licensed LinkedIn data provider
2. Accept user-supplied post URLs and call the official Comments API where the user has rights
3. Manual / semi-manual export + upload workflow
4. Apply for LinkedIn partner / restricted API access

## 3. AI / ML Method & Ranking Logic

Implemented in `src/ranking.py`.

### Feature Groups
| Component | Max Points | Signals |
|-----------|------------|---------|
| Role Relevance | 40 | Principal, Director, Trustee, Owner, Founder, Consultant, Advisor… |
| Indicator Strength | 30 | consultant, former principal, works with multiple schools, edu-entrepreneur, trustee… |
| Engagement Depth | 15 | # of discovered posts the person commented on |
| Contextual Signals | 15 | Domain keywords, India location, multi-school language |

### Explanation
Each profile receives a natural-language explanation built from the contributing factors. Scores are fully auditable.

### Why not pure keyword matching?
The assignment explicitly requires ranking by **professional context**. Role titles, career history indicators, and multi-school language carry more signal than the mere presence of the search phrase in a comment.

### Upgrade Path
- Embed headline + about text with `sentence-transformers`
- Compute cosine similarity to a target-persona description
- Use an LLM for nuanced classification and personalised outreach angles
- Learn weights from downstream conversion data

## 4. Limitations

- Test dataset only — not live LinkedIn data
- No real-time search (by design under current API constraints)
- Ranking is rule-based and deterministic in the MVP
- Personal data: only outreach-relevant fields are retained; production deployments must implement consent, retention, and purpose-limitation policies under applicable law (GDPR, DPDP Act, etc.)

## 5. Setup & Run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Optional CLI (same ranking engine):

```bash
python -m src.cli --phrase "K12 B2B Sales" --export results.json
```

## 6. Responsible Use

- Store only what the outreach use case needs
- Do not retain data longer than necessary
- Respect platform Terms of Service and data-protection regulations
- Prefer official or licensed data sources in production

---

*Document version: 1.0 · 2026-12-11*
