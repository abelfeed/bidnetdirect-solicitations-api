from __future__ import annotations

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

from abelfeed_bidnetdirect import BidNetDirectClient, __version__, fetch_solicitations
from abelfeed_bidnetdirect.cli import main as cli_main
from abelfeed_bidnetdirect.client import ACTOR_ID


class TestBidNetDirectClient(unittest.TestCase):
    def test_version_defined(self) -> None:
        self.assertTrue(__version__)

    def test_missing_token_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                BidNetDirectClient()

    @patch("abelfeed_bidnetdirect.client.ApifyClient")
    def test_fetch_calls_actor_with_expected_payload(self, mock_apify_cls: MagicMock) -> None:
        mock_instance = mock_apify_cls.return_value
        mock_instance.actor.return_value.call.return_value = {"defaultDatasetId": "ds-456"}
        mock_instance.dataset.return_value.iterate_items.return_value = [
            {"solicitationId": "1001", "title": "Bridge Rehabilitation RFP"}
        ]

        rows = fetch_solicitations(
            token="test-token",
            status="open",
            location="43",
            category="320204",
            bid_scope="federal",
            publish_date="HOURS_24",
            max_items=15,
            include_details=False,
            must_include_keywords=["bridge"],
            exclude_keywords=["janitorial"],
        )

        mock_apify_cls.assert_called_once_with("test-token")
        mock_instance.actor.assert_called_once_with(ACTOR_ID)
        mock_instance.actor.return_value.call.assert_called_once_with(
            run_input={
                "status": "open",
                "keywords": "",
                "location": "43",
                "category": "320204",
                "bidScope": "federal",
                "publishDate": "HOURS_24",
                "sortBy": "publicationDateDesc",
                "maxItems": 15,
                "includeDetails": False,
                "mustIncludeKeywords": ["bridge"],
                "excludeKeywords": ["janitorial"],
                "detailConcurrency": 6,
            }
        )
        self.assertEqual(rows[0]["solicitationId"], "1001")

    @patch("abelfeed_bidnetdirect.cli.BidNetDirectClient")
    def test_cli_outputs_valid_json(self, mock_client_cls: MagicMock) -> None:
        mock_client_cls.return_value.fetch.return_value = [{"solicitationId": "2002", "title": "Cyber Audit"}]
        argv = ["bidnetdirect-fetch", "--scope", "federal", "--keywords", "cyber", "--no-details", "--max-items", "5"]
        buf = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(buf):
            cli_main()

        mock_client_cls.return_value.fetch.assert_called_once_with(
            status="open",
            keywords="cyber",
            location="",
            category="",
            bid_scope="federal",
            publish_date="all",
            sort_by="publicationDateDesc",
            max_items=5,
            include_details=False,
            must_include_keywords=[],
            exclude_keywords=[],
        )
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed[0]["solicitationId"], "2002")

    def test_server_json_manifest_valid(self) -> None:
        manifest = json.loads((Path(__file__).resolve().parents[1] / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "io.github.abelfeed/bidnetdirect-solicitations")
        self.assertEqual(
            manifest["remotes"][0]["url"],
            "https://mcp.apify.com/?tools=abelfeed/bidnetdirect-solicitations-fast-api",
        )


if __name__ == "__main__":
    unittest.main()
