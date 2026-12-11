"""
EDXSO AI Intern Assignment — LinkedIn School Influencer Discovery Tool
MVP with clearly labelled test dataset (compliant with assignment constraints).

Full workflow:
1. Phrase Input
2. Post Discovery
3. Commenter Extraction
4. AI Analysis
5. Ranking
6. Results + Export
"""

import streamlit as st
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))
from ranking import rank_commenters, get_post_to_commenters_map

# ---------------------------------------------------------------------------
# Page Config & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="EDXSO | School Influencer Discovery",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0ea5e9 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 40px rgba(14, 165, 233, 0.25);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        opacity: 0.9;
        font-size: 1.05rem;
    }
    
    .stage-badge {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
        margin-top: 0.8rem;
    }
    
    .metric-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        text-align: center;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 1.8rem;
        color: #0ea5e9;
        font-weight: 700;
    }
    .metric-card p {
        margin: 0.3rem 0 0 0;
        color: #64748b;
        font-size: 0.9rem;
    }
    
    .post-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #0ea5e9;
        border-radius: 10px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    
    .profile-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        transition: box-shadow 0.2s;
    }
    .profile-card:hover {
        box-shadow: 0 4px 12px rgba(14, 165, 233, 0.12);
    }
    
    .priority-high { color: #16a34a; font-weight: 600; }
    .priority-medium { color: #d97706; font-weight: 600; }
    .priority-lower { color: #64748b; font-weight: 600; }
    
    .tag {
        display: inline-block;
        background: #e0f2fe;
        color: #0369a1;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.75rem;
        margin: 0.15rem 0.25rem 0.15rem 0;
        font-weight: 500;
    }
    
    .warning-box {
        background: #fff7ed;
        border: 1px solid #fdba74;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #9a3412;
    }
    
    .success-box {
        background: #f0fdf4;
        border: 1px solid #86efac;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        color: #166534;
    }
    
    div[data-testid="stSidebar"] {
        background: #0f172a;
    }
    div[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    div[data-testid="stSidebar"] .stSelectbox label,
    div[data-testid="stSidebar"] .stRadio label {
        color: #94a3b8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------
@st.cache_data
def load_dataset():
    data_path = Path(__file__).parent / "data" / "test_dataset.json"
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)

dataset = load_dataset()
POSTS = dataset["posts"]
COMMENTERS = dataset["commenters"]
META = dataset["meta"]

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎓 EDXSO Discovery")
    st.markdown("---")
    
    st.markdown("### Workflow Stages")
    stage = st.radio(
        "Navigate",
        [
            "1. Phrase Input",
            "2. Post Discovery",
            "3. Commenter Extraction",
            "4. AI Analysis & Ranking",
            "5. Results & Export",
            "📊 Dashboard",
            "📄 Technical Note"
        ],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### Filters (Analysis view)")
    min_score = st.slider("Minimum Relevance Score", 0, 100, 0, 5)
    priority_filter = st.multiselect(
        "Priority",
        ["High", "Medium", "Lower"],
        default=["High", "Medium", "Lower"]
    )
    indicator_filter = st.multiselect(
        "Persona Indicators",
        sorted(list({ind for c in COMMENTERS for ind in c.get("indicators", [])})),
        default=[]
    )
    
    st.markdown("---")
    st.caption("Data Mode: **TEST DATASET**")
    st.caption(META["label"])
    st.caption(f"Generated: {META['date']}")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>School Influencer Discovery Tool</h1>
    <p>AI-powered discovery of relevant people in the school education ecosystem — starting from a search phrase</p>
    <div>
        <span class="stage-badge">Phrase → Posts → Commenters → AI Rank → Outreach</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="warning-box">
    <strong>⚠️ Data Notice:</strong> {META['label']}. {META['description']} 
    In production, the data layer would be replaced by an authorised provider or user-supplied post URLs + permitted APIs.
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session State
# ---------------------------------------------------------------------------
if "phrase" not in st.session_state:
    st.session_state.phrase = "K12 B2B Sales"
if "ranked" not in st.session_state:
    st.session_state.ranked = rank_commenters(COMMENTERS, st.session_state.phrase)

# ---------------------------------------------------------------------------
# STAGE 1: Phrase Input
# ---------------------------------------------------------------------------
if stage.startswith("1."):
    st.header("1. Phrase Input")
    st.markdown("Enter any search phrase. The demo defaults to the assignment test phrase.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        phrase = st.text_input(
            "Search Phrase",
            value=st.session_state.phrase,
            placeholder="e.g. K12 B2B Sales, School Leadership, EdTech Procurement..."
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Run Discovery →", type="primary", use_container_width=True):
            st.session_state.phrase = phrase.strip() or "K12 B2B Sales"
            st.session_state.ranked = rank_commenters(COMMENTERS, st.session_state.phrase)
            st.success(f"Phrase set to **{st.session_state.phrase}**. Proceed to Post Discovery.")
    
    st.markdown("---")
    st.subheader("How it works")
    st.markdown("""
    - The tool accepts **any phrase** via UI (or CLI in the full repository).
    - In a production setting with authorised data access, this phrase would drive a LinkedIn post search.
    - For this MVP we use a high-quality **test dataset** keyed to the demo phrase **"K12 B2B Sales"**.
    - Changing the phrase re-runs the AI ranking explanations so they stay contextually relevant.
    """)
    
    st.info(f"Current active phrase: **{st.session_state.phrase}**")

# ---------------------------------------------------------------------------
# STAGE 2: Post Discovery
# ---------------------------------------------------------------------------
elif stage.startswith("2."):
    st.header("2. Post Discovery")
    st.markdown(f"Showing **5 recent posts** related to **\"{st.session_state.phrase}\"** (test dataset).")
    
    st.markdown(f"""
    <div class="success-box">
        ✅ Extracted <strong>5 posts</strong> with URL, author, date, and snippet.
    </div>
    """, unsafe_allow_html=True)
    
    for i, post in enumerate(POSTS, 1):
        st.markdown(f"""
        <div class="post-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div>
                    <strong style="font-size:1.1rem;">Post {i}</strong>
                    <span class="tag">{post['date']}</span>
                </div>
                <div style="color:#64748b; font-size:0.85rem;">
                    👍 {post['likes']} &nbsp; 💬 {post['comments_count']}
                </div>
            </div>
            <p style="margin:0.6rem 0 0.4rem 0; color:#334155;">{post['snippet']}</p>
            <div style="font-size:0.9rem; color:#64748b;">
                <strong>Author:</strong> {post['author_name']} — {post['author_headline']}<br>
                <strong>Profile:</strong> <a href="{post['author_profile']}" target="_blank">{post['author_profile']}</a><br>
                <strong>Post URL:</strong> <a href="{post['url']}" target="_blank">{post['url']}</a>
            </div>
            <div style="margin-top:0.6rem;">
                {''.join(f'<span class="tag">{t}</span>' for t in post.get('topic_tags', []))}
            </div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# STAGE 3: Commenter Extraction
# ---------------------------------------------------------------------------
elif stage.startswith("3."):
    st.header("3. Commenter Extraction")
    st.markdown("All unique people who commented on the discovered posts, with post-to-commenter traceability.")
    
    post_map = get_post_to_commenters_map(POSTS, COMMENTERS)
    
    st.markdown(f"""
    <div class="success-box">
        ✅ Extracted <strong>{len(COMMENTERS)} unique commenters</strong> (de-duplicated across posts).
    </div>
    """, unsafe_allow_html=True)
    
    # Traceability table
    st.subheader("Post → Commenters Traceability")
    for post in POSTS:
        names = post_map.get(post["id"], [])
        with st.expander(f"**{post['id']}** — {post['author_name']} ({post['date']}) — {len(names)} commenters"):
            st.markdown(f"**Post snippet:** {post['snippet'][:180]}...")
            st.markdown("**Commenters:**")
            for n in names:
                st.markdown(f"- {n}")
    
    st.subheader("All Commenter Profile Links")
    rows = []
    for c in COMMENTERS:
        rows.append({
            "Name": c["name"],
            "Profile URL": c["profile_url"],
            "Role": c["current_role"],
            "Organisation": c["organisation"],
            "Posts Commented": ", ".join(c["commented_on_posts"])
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# STAGE 4: AI Analysis & Ranking
# ---------------------------------------------------------------------------
elif stage.startswith("4."):
    st.header("4. AI Analysis & Ranking")
    st.markdown("""
    Each commenter is scored on **professional context** (not pure keyword match):
    - **Role relevance** (Principal, Director, Trustee, Owner, Consultant…)
    - **Persona indicators** (consultant, former principal, multi-school, edu-entrepreneur…)
    - **Engagement depth** (number of relevant posts commented on)
    - **Contextual / domain signals** (headline, about, location, school-network language)
    
    See the Technical Note for full methodology.
    """)
    
    ranked = st.session_state.ranked
    
    # Apply filters
    filtered = [
        r for r in ranked
        if r["relevance_score"] >= min_score
        and r["priority"] in priority_filter
        and (not indicator_filter or any(ind in r.get("indicators", []) for ind in indicator_filter))
    ]
    
    st.markdown(f"**Showing {len(filtered)} of {len(ranked)} ranked profiles** (after filters)")
    
    for rank, person in enumerate(filtered, 1):
        priority_class = f"priority-{person['priority'].lower()}"
        breakdown = person["score_breakdown"]
        
        with st.container():
            st.markdown(f"""
            <div class="profile-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="font-size:1.3rem; font-weight:700; color:#0f172a;">#{rank} {person['name']}</span>
                        <span class="{priority_class}" style="margin-left:0.75rem;">{person['priority']} Priority</span>
                    </div>
                    <div style="text-align:right;">
                        <span style="font-size:1.6rem; font-weight:700; color:#0ea5e9;">{person['relevance_score']}</span>
                        <span style="color:#64748b; font-size:0.85rem;"> / 100</span>
                    </div>
                </div>
                <p style="margin:0.4rem 0; color:#475569;">{person['headline']}</p>
                <div style="font-size:0.9rem; color:#64748b; margin-bottom:0.6rem;">
                    <strong>{person['current_role']}</strong> @ {person['organisation']} · {person['location']}
                </div>
                <div>
                    {''.join(f'<span class="tag">{ind}</span>' for ind in person.get('indicators', []))}
                </div>
                <p style="margin:0.8rem 0 0.4rem 0; font-size:0.95rem; color:#334155;">
                    <strong>Why this match:</strong> {person['explanation']}
                </p>
                <div style="font-size:0.8rem; color:#94a3b8;">
                    Score breakdown → Role: {breakdown['role']} · Indicators: {breakdown['indicators']} · 
                    Engagement: {breakdown['engagement']} · Context: {breakdown['context']}
                </div>
                <div style="margin-top:0.5rem; font-size:0.85rem;">
                    <a href="{person['profile_url']}" target="_blank">View LinkedIn Profile →</a>
                    &nbsp;·&nbsp; Commented on: {', '.join(person['commented_on_posts'])}
                </div>
            </div>
            """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# STAGE 5: Results & Export
# ---------------------------------------------------------------------------
elif stage.startswith("5."):
    st.header("5. Results & Export")
    st.markdown("Full ranked results with post-to-commenter traceability. Export ready for outreach workflows.")
    
    ranked = st.session_state.ranked
    
    # Summary metrics
    c1, c2, c3, c4 = st.columns(4)
    high = sum(1 for r in ranked if r["priority"] == "High")
    med = sum(1 for r in ranked if r["priority"] == "Medium")
    with c1:
        st.markdown(f'<div class="metric-card"><h3>{len(POSTS)}</h3><p>Posts Discovered</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><h3>{len(ranked)}</h3><p>Unique Commenters</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><h3>{high}</h3><p>High Priority</p></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><h3>{med}</h3><p>Medium Priority</p></div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Build export dataframe
    export_rows = []
    for r in ranked:
        export_rows.append({
            "rank": ranked.index(r) + 1,
            "name": r["name"],
            "profile_url": r["profile_url"],
            "current_role": r["current_role"],
            "organisation": r["organisation"],
            "location": r["location"],
            "headline": r["headline"],
            "indicators": " | ".join(r.get("indicators", [])),
            "relevance_score": r["relevance_score"],
            "priority": r["priority"],
            "score_role": r["score_breakdown"]["role"],
            "score_indicators": r["score_breakdown"]["indicators"],
            "score_engagement": r["score_breakdown"]["engagement"],
            "score_context": r["score_breakdown"]["context"],
            "explanation": r["explanation"],
            "commented_on_posts": " | ".join(r["commented_on_posts"]),
            "sample_comment": r.get("sample_comment", ""),
            "phrase": st.session_state.phrase
        })
    
    df = pd.DataFrame(export_rows)
    
    st.subheader("Ranked Results Table")
    st.dataframe(
        df[["rank", "name", "current_role", "organisation", "location", "relevance_score", "priority", "indicators"]],
        use_container_width=True,
        hide_index=True
    )
    
    # Exports
    st.subheader("Download")
    col_csv, col_json = st.columns(2)
    
    csv_data = df.to_csv(index=False).encode("utf-8")
    with col_csv:
        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name=f"edxso_influencers_{st.session_state.phrase.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    json_payload = {
        "meta": {
            "phrase": st.session_state.phrase,
            "generated_at": datetime.now().isoformat(),
            "data_source": META["label"],
            "post_count": len(POSTS),
            "commenter_count": len(ranked)
        },
        "posts": POSTS,
        "ranked_commenters": export_rows
    }
    with col_json:
        st.download_button(
            "⬇️ Download JSON",
            data=json.dumps(json_payload, indent=2, ensure_ascii=False),
            file_name=f"edxso_influencers_{st.session_state.phrase.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    st.markdown("---")
    st.subheader("Sample Outreach Angle (generated)")
    top = ranked[0] if ranked else None
    if top:
        st.markdown(f"""
        **Suggested first touch for #{1} {top['name']}** ({top['priority']} priority, score {top['relevance_score']}):
        
        > Hi {top['name'].split()[0]}, I noticed your thoughtful comment on recent discussions around K12 B2B sales and school decision-making. 
        > Given your work as {top['current_role']} at {top['organisation']}, I thought you might find value in how EDXSO partners with school leaders 
        > on evaluation, advisory and customised solutions. Would you be open to a short conversation?
        """)

# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------
elif stage.startswith("📊"):
    st.header("Dashboard")
    
    ranked = st.session_state.ranked
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Posts", len(POSTS))
    with c2:
        st.metric("Commenters", len(ranked))
    with c3:
        st.metric("High Priority", sum(1 for r in ranked if r["priority"] == "High"))
    with c4:
        avg = sum(r["relevance_score"] for r in ranked) / max(len(ranked), 1)
        st.metric("Avg Relevance", f"{avg:.1f}")
    
    st.markdown("---")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("Priority Distribution")
        priority_counts = pd.Series([r["priority"] for r in ranked]).value_counts()
        st.bar_chart(priority_counts)
    
    with col_b:
        st.subheader("Top Indicators")
        from collections import Counter
        all_inds = [ind for r in ranked for ind in r.get("indicators", [])]
        ind_counts = Counter(all_inds).most_common(8)
        if ind_counts:
            ind_df = pd.DataFrame(ind_counts, columns=["Indicator", "Count"]).set_index("Indicator")
            st.bar_chart(ind_df)
    
    st.subheader("Score Distribution")
    scores_df = pd.DataFrame({
        "Name": [r["name"] for r in ranked],
        "Relevance": [r["relevance_score"] for r in ranked]
    }).set_index("Name")
    st.bar_chart(scores_df)
    
    st.subheader("Location Snapshot")
    locs = pd.Series([r["location"].split(",")[0] for r in ranked]).value_counts()
    st.write(locs)

# ---------------------------------------------------------------------------
# TECHNICAL NOTE
# ---------------------------------------------------------------------------
elif stage.startswith("📄"):
    st.header("Technical Note")
    
    st.markdown(f"""
### Architecture

| Layer | Implementation |
|-------|----------------|
| UI | Streamlit (responsive, multi-stage navigation) |
| Data | JSON test dataset (clearly labelled) |
| Ranking Engine | Deterministic multi-factor scorer (`src/ranking.py`) |
| Export | CSV + JSON with full traceability |
| Extensibility | Swap data layer for authorised provider / user-supplied URLs |

### Data Retrieval Approach

LinkedIn does **not** offer a public self-serve API for:
- Phrase-based post search across the network
- Reading comments on arbitrary third-party posts

Official APIs (Comments API, Posts API, Social Metadata) are restricted to:
- Organisation pages the authenticated member administers, or
- Restricted partner programmes (`r_member_social` etc.)

**This MVP therefore uses a clearly labelled synthetic test dataset** that mirrors the required output shape:
- 5 realistic posts on the theme "K12 B2B Sales"
- 15 unique commenters with rich professional context
- Full post → commenter linkage

**Compliant production paths:**
1. Licensed / authorised third-party LinkedIn data provider
2. User-supplied post URLs + official Comments API (where the user has rights)
3. Manual export + upload workflow
4. LinkedIn partner API access (if granted)

### AI / ML Method & Ranking Logic

The ranking module (`src/ranking.py`) evaluates **professional context**, not exact keyword matches alone.

**Scoring components (max 100):**
1. **Role Relevance (0–40)** — Principal, Director, Trustee, Owner, Founder, Consultant, Advisor…
2. **Indicator Strength (0–30)** — Explicit persona tags (consultant, former principal, works with multiple schools, edu-entrepreneur, trustee…)
3. **Engagement Depth (0–15)** — Number of discovered posts the person commented on
4. **Contextual Signals (0–15)** — Domain keyword overlap, India location relevance, multi-school language

**Explanation generation** is transparent and factor-based so every score can be audited.

**Production upgrade path:**
- Replace rule-based context score with sentence-transformer embeddings + cosine similarity to a “target persona” description
- Add LLM classification for nuanced persona fit and outreach angle generation
- Continuously retrain weights from outreach conversion data

### Limitations

- Test dataset only — not live LinkedIn data
- Ranking is explainable and deterministic; not a learned model in this MVP
- No real-time post search (by design, given API constraints)
- Personal data handling: only fields needed for outreach ranking are retained; production must follow applicable data-protection rules (consent, retention, purpose limitation)

### Setup

```bash
# Clone
git clone <repo-url>
cd edxso-influencer-discovery

# Install
pip install -r requirements.txt

# Run
streamlit run app.py
```

### Extra Features Included

- Multi-stage guided workflow UI
- Filters (score, priority, persona indicators)
- Interactive dashboard (distributions, locations)
- One-click CSV & JSON export with full provenance
- Sample outreach angle for top match
- Post → commenter traceability matrix
- Technical documentation inside the app
- Clear data-source labelling on every screen

### Success Criteria Mapping

| Requirement | Status |
|-------------|--------|
| Phrase input | ✅ |
| 5 recent post links + metadata | ✅ |
| All commenter profile links, de-duplicated | ✅ |
| AI analysis (role, org, location, indicators) | ✅ |
| Relevance score + explanation | ✅ |
| Ranking by professional context | ✅ |
| Export CSV/JSON with traceability | ✅ |
| Real or clearly labelled test data | ✅ Test dataset |
| No unauthorised scraping | ✅ |
| Working end-to-end MVP | ✅ |
| Documentation & demo-ready | ✅ |
    """)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption("EDXSO AI Intern Assignment · School Influencer Discovery Tool · Built with Streamlit · Test Dataset Mode")
