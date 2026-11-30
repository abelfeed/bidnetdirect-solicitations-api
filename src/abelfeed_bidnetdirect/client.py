"""Client wrapper around abelfeed/bidnetdirect-solicitations-fast-api on Apify."""

from __future__ import annotations

import os
from typing import Any

from apify_client import ApifyClient

ACTOR_ID = "abelfeed/bidnetdirect-solicitations-fast-api"


class BidNetDirectClient:
    """Typed wrapper to query open and closed US government solicitations from BidNet Direct."""

    def __init__(self, token: str | None = None) -> None:
        api_token = token or os.environ.get("APIFY_TOKEN")
        if not api_token:
            raise ValueError(
                "Missing Apify API token. Pass token=... or set the APIFY_TOKEN environment variable."
            )
        self._client = ApifyClient(api_token)

    def fetch(
        self,
        *,
        status: str = "open",
        keywords: str = "",
        location: str = "",
        category: str = "",
        bid_scope: str = "all",
        publish_date: str = "all",
        sort_by: str = "publicationDateDesc",
        max_items: int = 25,
        include_details: bool = True,
        must_include_keywords: list[str] | None = None,
        exclude_keywords: list[str] | None = None,
        detail_concurrency: int = 6,
    ) -> list[dict[str, Any]]:
        run_input: dict[str, Any] = {
            "status": status,
            "keywords": keywords,
            "location": location,
            "category": category,
            "bidScope": bid_scope,
            "publishDate": publish_date,
            "sortBy": sort_by,
            "maxItems": max_items,
            "includeDetails": include_details,
            "mustIncludeKeywords": must_include_keywords or [],
            "excludeKeywords": exclude_keywords or [],
            "detailConcurrency": detail_concurrency,
        }
        run = self._client.actor(ACTOR_ID).call(run_input=run_input)
        dataset_id = run["defaultDatasetId"]
        return list(self._client.dataset(dataset_id).iterate_items())


def fetch_solicitations(**kwargs: Any) -> list[dict[str, Any]]:
    """Convenience function reading APIFY_TOKEN from environment."""
    token = kwargs.pop("token", None)
    return BidNetDirectClient(token=token).fetch(**kwargs)
