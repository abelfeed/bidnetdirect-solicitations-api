"""CLI entry point: bidnetdirect-fetch."""

from __future__ import annotations

import argparse
import json
import sys

from .client import BidNetDirectClient


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="bidnetdirect-fetch",
        description="Fetch US government RFPs/RFQs from BidNet Direct via Abelfeed Fast API.",
    )
    parser.add_argument("--status", choices=["open", "closed"], default="open")
    parser.add_argument("--keywords", default="", help="Search keywords")
    parser.add_argument("--location", default="", help="US state name or BidNet location ID (e.g. California or 43)")
    parser.add_argument("--category", default="", help="NAICS category name or ID (e.g. Construction or 320204)")
    parser.add_argument(
        "--scope",
        choices=["all", "member_agency", "state_local", "federal"],
        default="all",
    )
    parser.add_argument("--publish-date", choices=["all", "HOURS_24", "WEEK_1"], default="all")
    parser.add_argument("--sort-by", default="publicationDateDesc")
    parser.add_argument("--max-items", type=int, default=25)
    parser.add_argument("--no-details", action="store_true", help="Listing fields only (skip detail pages)")
    parser.add_argument("--must-include", nargs="*", default=[], help="Post-filter keywords to require")
    parser.add_argument("--exclude", nargs="*", default=[], help="Post-filter keywords to exclude")
    parser.add_argument("--token", default=None, help="Apify API token (or set APIFY_TOKEN)")
    parser.add_argument("--output", "-o", default=None, help="Optional JSON output file path")
    args = parser.parse_args()

    client = BidNetDirectClient(token=args.token)
    items = client.fetch(
        status=args.status,
        keywords=args.keywords,
        location=args.location,
        category=args.category,
        bid_scope=args.scope,
        publish_date=args.publish_date,
        sort_by=args.sort_by,
        max_items=args.max_items,
        include_details=not args.no_details,
        must_include_keywords=args.must_include,
        exclude_keywords=args.exclude,
    )
    payload = json.dumps(items, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(payload)
        print(f"Saved {len(items)} solicitations to {args.output}", file=sys.stderr)
    else:
        print(payload)


if __name__ == "__main__":
    main()
