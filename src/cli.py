"""
Simple CLI for the EDXSO School Influencer Discovery Tool.
Usage:
    python -m src.cli --phrase "K12 B2B Sales" --export results.json
"""

import argparse
import json
from pathlib import Path
from datetime import datetime

from ranking import rank_commenters


def main():
    parser = argparse.ArgumentParser(description="EDXSO School Influencer Discovery CLI")
    parser.add_argument("--phrase", default="K12 B2B Sales", help="Search phrase")
    parser.add_argument("--export", default=None, help="Path to export JSON results")
    parser.add_argument("--data", default=None, help="Path to dataset JSON (optional)")
    args = parser.parse_args()

    data_path = Path(args.data) if args.data else Path(__file__).parent.parent / "data" / "test_dataset.json"
    with open(data_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    print("=" * 60)
    print("EDXSO School Influencer Discovery Tool (CLI)")
    print("=" * 60)
    print(f"Data source : {dataset['meta']['label']}")
    print(f"Phrase      : {args.phrase}")
    print(f"Posts       : {len(dataset['posts'])}")
    print(f"Commenters  : {len(dataset['commenters'])}")
    print("-" * 60)

    print("\n[1/3] Post Discovery")
    for i, p in enumerate(dataset["posts"], 1):
        print(f"  {i}. {p['date']} | {p['author_name']}")
        print(f"     {p['url']}")
        print(f"     {p['snippet'][:100]}...")

    print("\n[2/3] Commenter Extraction")
    for c in dataset["commenters"]:
        print(f"  • {c['name']} — {c['profile_url']}")
        print(f"    Posts: {', '.join(c['commented_on_posts'])}")

    print("\n[3/3] AI Analysis & Ranking")
    ranked = rank_commenters(dataset["commenters"], args.phrase)
    for i, r in enumerate(ranked, 1):
        print(f"\n  #{i}  {r['name']}  [{r['priority']}]  Score: {r['relevance_score']}")
        print(f"      {r['current_role']} @ {r['organisation']}")
        print(f"      {r['explanation'][:140]}...")

    if args.export:
        payload = {
            "meta": {
                "phrase": args.phrase,
                "generated_at": datetime.now().isoformat(),
                "data_source": dataset["meta"]["label"]
            },
            "posts": dataset["posts"],
            "ranked_commenters": ranked
        }
        out = Path(args.export)
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n✅ Exported to {out.resolve()}")

    print("\nDone.")


if __name__ == "__main__":
    main()
