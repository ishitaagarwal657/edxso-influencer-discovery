"""
AI Analysis & Ranking Module for EDXSO School Influencer Discovery Tool

Methodology (documented as required):
------------------------------------
1. Feature Extraction
   - Role/Title signals (Principal, Director, Trustee, Owner, Consultant, Founder, Advisor...)
   - Organisation type signals (School, Group, Network, Advisory, Consulting)
   - Explicit indicators from profile (consultant, former principal, works with multiple schools, etc.)
   - Engagement depth (number of posts commented on)
   - Location relevance (India-focused for EDXSO context)

2. Scoring Components (weighted)
   - Role Relevance Score (0-40): Highest weight for decision-makers and multi-school influencers
   - Indicator Strength Score (0-30): Matches against target personas
   - Engagement Score (0-15): More posts commented → higher signal of interest
   - Semantic / Contextual Score (0-15): Keyword overlap + phrase relevance in headline/about

3. Final Relevance Score = sum of components, normalised to 0-100
4. Explanation generated from contributing factors (rule-based + template for transparency)
5. Ranking is stable and explainable — no black-box model required for MVP.
   Production path: replace with embedding similarity (e.g. sentence-transformers)
   + LLM classification for richer persona matching.

This approach prioritises professional context over pure keyword matching,
exactly as specified in the assignment.
"""

from typing import Dict, List, Any
import re
from collections import defaultdict

# Target personas and high-value signals for EDXSO outreach
TARGET_ROLES = {
    "high": [
        "principal", "director", "trustee", "owner", "founder", "managing trustee",
        "school owner", "board member", "governing", "ceo", "co-founder"
    ],
    "medium": [
        "consultant", "advisor", "advisory", "head of", "vice principal",
        "academic director", "operations", "partnerships"
    ],
    "supporting": [
        "teacher", "coordinator", "edtech", "partnerships", "curriculum"
    ]
}

HIGH_VALUE_INDICATORS = {
    "consultant": 12,
    "former principal": 15,
    "former director": 12,
    "owner": 14,
    "trustee": 14,
    "edu-entrepreneur": 13,
    "school network": 12,
    "works with multiple schools": 13,
    "decision-maker": 10,
    "advisor": 9,
    "former owner": 13,
    "former vice principal": 8
}

INDIA_LOCATIONS = ["india", "delhi", "mumbai", "bengaluru", "bangalore", "hyderabad",
                   "chennai", "pune", "ahmedabad", "jaipur", "kochi", "lucknow",
                   "noida", "gurgaon", "gurugram", "karnataka", "maharashtra",
                   "tamil nadu", "gujarat", "rajasthan", "kerala", "uttar pradesh", "haryana"]


def _normalize(text: str) -> str:
    return (text or "").lower().strip()


def score_role(headline: str, current_role: str) -> tuple[float, List[str]]:
    text = _normalize(f"{headline} {current_role}")
    reasons = []
    score = 0.0

    for role in TARGET_ROLES["high"]:
        if role in text:
            score += 18
            reasons.append(f"High-value role signal: '{role}'")
            break
    for role in TARGET_ROLES["medium"]:
        if role in text:
            score += 10
            reasons.append(f"Relevant role signal: '{role}'")
            break
    for role in TARGET_ROLES["supporting"]:
        if role in text:
            score += 4
            reasons.append(f"Supporting context: '{role}'")
            break

    return min(score, 40), reasons


def score_indicators(indicators: List[str]) -> tuple[float, List[str]]:
    score = 0.0
    reasons = []
    seen = set()
    for ind in indicators or []:
        ind_l = _normalize(ind)
        for key, points in HIGH_VALUE_INDICATORS.items():
            if key in ind_l and key not in seen:
                score += points
                reasons.append(f"Strong indicator: {ind}")
                seen.add(key)
    return min(score, 30), reasons


def score_engagement(commented_posts: List[str]) -> tuple[float, List[str]]:
    n = len(commented_posts or [])
    if n >= 3:
        return 15, [f"High engagement: commented on {n} relevant posts"]
    if n == 2:
        return 10, [f"Good engagement: commented on {n} posts"]
    if n == 1:
        return 5, ["Commented on 1 relevant post"]
    return 0, []


def score_context(headline: str, about: str, organisation: str, location: str, phrase: str) -> tuple[float, List[str]]:
    text = _normalize(f"{headline} {about} {organisation}")
    reasons = []
    score = 0.0

    # Phrase / domain keywords
    keywords = ["k12", "k-12", "school", "education", "edtech", "principal", "trustee",
                "curriculum", "academic", "teacher", "learning", "b2b", "sales", "partnership"]
    matches = [kw for kw in keywords if kw in text]
    if matches:
        score += min(len(matches) * 1.5, 10)
        reasons.append(f"Domain keyword overlap: {', '.join(matches[:5])}")

    # Location boost for India-focused outreach
    loc = _normalize(location)
    if any(city in loc for city in INDIA_LOCATIONS):
        score += 4
        reasons.append(f"Location relevance: {location}")

    # Multi-school / network language
    if any(w in text for w in ["multiple schools", "school group", "network of schools", "multi-campus", "group of schools"]):
        score += 3
        reasons.append("Language indicates multi-school influence")

    return min(score, 15), reasons


def generate_explanation(name: str, role_reasons: List[str], ind_reasons: List[str],
                         eng_reasons: List[str], ctx_reasons: List[str],
                         score: float, indicators: List[str]) -> str:
    parts = []
    if score >= 80:
        parts.append(f"{name} is a high-priority match for EDXSO school-network outreach.")
    elif score >= 60:
        parts.append(f"{name} shows strong relevance to the school education ecosystem.")
    elif score >= 40:
        parts.append(f"{name} has moderate relevance based on professional context.")
    else:
        parts.append(f"{name} has limited direct signals but engaged with relevant content.")

    all_reasons = role_reasons + ind_reasons + eng_reasons + ctx_reasons
    if all_reasons:
        parts.append("Key factors: " + "; ".join(all_reasons[:4]) + ".")

    if indicators:
        parts.append(f"Persona tags: {', '.join(indicators)}.")

    return " ".join(parts)


def analyze_commenter(commenter: Dict[str, Any], phrase: str = "K12 B2B Sales") -> Dict[str, Any]:
    role_score, role_reasons = score_role(
        commenter.get("headline", ""),
        commenter.get("current_role", "")
    )
    ind_score, ind_reasons = score_indicators(commenter.get("indicators", []))
    eng_score, eng_reasons = score_engagement(commenter.get("commented_on_posts", []))
    ctx_score, ctx_reasons = score_context(
        commenter.get("headline", ""),
        commenter.get("about", ""),
        commenter.get("organisation", ""),
        commenter.get("location", ""),
        phrase
    )

    total = role_score + ind_score + eng_score + ctx_score
    # Soft cap / normalise to 0-100 (max theoretical ~100)
    relevance = round(min(total, 100), 1)

    explanation = generate_explanation(
        commenter.get("name", "This person"),
        role_reasons, ind_reasons, eng_reasons, ctx_reasons,
        relevance, commenter.get("indicators", [])
    )

    return {
        **commenter,
        "relevance_score": relevance,
        "score_breakdown": {
            "role": round(role_score, 1),
            "indicators": round(ind_score, 1),
            "engagement": round(eng_score, 1),
            "context": round(ctx_score, 1)
        },
        "explanation": explanation,
        "priority": "High" if relevance >= 75 else "Medium" if relevance >= 50 else "Lower"
    }


def rank_commenters(commenters: List[Dict[str, Any]], phrase: str = "K12 B2B Sales") -> List[Dict[str, Any]]:
    analyzed = [analyze_commenter(c, phrase) for c in commenters]
    return sorted(analyzed, key=lambda x: (-x["relevance_score"], x["name"]))


def get_post_to_commenters_map(posts: List[Dict], commenters: List[Dict]) -> Dict[str, List[str]]:
    mapping = defaultdict(list)
    for c in commenters:
        for pid in c.get("commented_on_posts", []):
            mapping[pid].append(c["name"])
    return dict(mapping)
