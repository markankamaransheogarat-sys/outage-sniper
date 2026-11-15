#!/usr/bin/env python3
"""
Unit & Integration tests for outage-sniper (7-Layer Probe Engine, Contact Vault & SQLite State Machine).
"""

import tempfile
import unittest
from pathlib import Path

from outage_sniper import (
    OutageSniperDB,
    ProbeResult,
    build_pitch_message,
    compute_ev_score,
    extract_contacts_and_stack,
    normalize_domain,
    probe_domain,
)


class TestOutageSniper(unittest.TestCase):
    def test_normalize_domain(self):
        self.assertEqual(
            normalize_domain("https://www.Example.COM:8443/checkout?id=1"),
            "example.com",
        )
        self.assertEqual(normalize_domain("  http://sub.shop.ru/path "), "sub.shop.ru")
        self.assertEqual(normalize_domain(""), "")

    def test_extract_contacts_and_stack(self):
        sample_html = """
        <html>
        <head>
            <script src="https://mc.yandex.ru/metrika/tag.js"></script>
            <script src="https://widget.cloudpayments.ru/bundles/cloudpayments.js"></script>
            <link href="/bitrix/templates/main/styles.css" rel="stylesheet">
        </head>
        <body>
            <a href="https://t.me/share/url?url=test">Share</a>
            <a href="https://t.me/news_feed_bot">News Bot</a>
            <a href="https://t.me/shop_support_24">Support TG</a>
            <a href="tg://resolve?domain=owner_direct">Owner</a>
            <a href="mailto:admin@myshop.ru">Email</a>
            <a href="tel:+7 (999) 123-45-67">Call</a>
            <div>Powered by cryptocloud.plus</div>
        </body>
        </html>
        """
        data = extract_contacts_and_stack(sample_html, "myshop.ru")
        self.assertIn("@shop_support_24", data["tg_contacts"])
        self.assertIn("@owner_direct", data["tg_contacts"])
        # Support/owner handles should be prioritized before generic bot handles
        self.assertIn(data["tg_contacts"][0], ("@owner_direct", "@shop_support_24"))
        self.assertEqual(data["tg_contacts"][-1], "@news_feed_bot")
        self.assertNotIn("@share", data["tg_contacts"])
        self.assertIn("admin@myshop.ru", data["emails"])
        self.assertIn("+79991234567", data["phones"])
        self.assertIn("CloudPayments", data["payment_gateways"])
        self.assertIn("CryptoCloud", data["payment_gateways"])
        self.assertIn("Yandex.Metrika", data["ad_pixels"])
        self.assertIn("1C-Bitrix", data["cms_stack"])

    def test_ev_scorer_and_pitch_builder(self):
        res = ProbeResult(
            domain="broken-exchange.io",
            vertical="crypto_exchanger",
            healthy=False,
            fault_code="CLOUDFLARE_522",
            fault_severity="CRITICAL",
            fault_summary="Cloudflare 522: Connection Timed Out",
            http_status=522,
            ssl_days_left=45.0,
            curl_evidence="$ curl -Iv https://broken-exchange.io/ -> HTTP/522",
            tg_contacts=["@broken_admin"],
            payment_gateways=["CryptoCloud"],
            ad_pixels=["Yandex.Metrika"],
        )
        score = compute_ev_score(res)
        self.assertEqual(score, 100)
        pitch = build_pitch_message(
            res,
            {
                "proxy_network": {"pitch_line": "Proxy6 link"},
                "payment_backup": {"pitch_line": "WantToPay link"},
            },
        )
        self.assertIn("broken-exchange.io", pitch)
        self.assertIn("@broken_admin", pitch)
        self.assertIn("CLOUDFLARE_522", pitch)
        self.assertIn("Proxy6 link", pitch)

    def test_sqlite_contact_preservation_across_outage(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test_sniper.db"
            db = OutageSniperDB(db_path=db_path)
            db.upsert_targets([("store24.ru", "ecommerce")])

            # Step 1: Site is healthy and we scrape its Telegram handle & payment gateway
            healthy_res = ProbeResult(
                domain="store24.ru",
                vertical="ecommerce",
                checked_at="2026-11-15T12:00:00Z",
                healthy=True,
                fault_code="OK",
                http_status=200,
                tg_contacts=["@store24_boss"],
                emails=["ceo@store24.ru"],
                payment_gateways=["YooKassa"],
                ad_pixels=["Yandex.Metrika"],
            )
            db.record_probe(healthy_res, confirmed=False)

            # Step 2: Site crashes with 502 Bad Gateway (HTML now has zero contacts)
            crash_res = ProbeResult(
                domain="store24.ru",
                vertical="ecommerce",
                checked_at="2026-11-15T12:03:00Z",
                healthy=False,
                fault_code="HTTP_502",
                fault_severity="CRITICAL",
                fault_summary="HTTP 502 Bad Gateway",
                http_status=502,
                tg_contacts=[],
                emails=[],
                ev_score=95,
                pitch_message="Urgent fix",
            )
            db.record_probe(crash_res, confirmed=True)

            # Verify pre-cached contacts were preserved in DB and copied into incident record!
            meta = db.get_cached_meta("store24.ru")
            self.assertEqual(meta["tg_contacts"], ["@store24_boss"])
            self.assertEqual(meta["emails"], ["ceo@store24.ru"])
            self.assertEqual(meta["payment_gateways"], ["YooKassa"])
            self.assertEqual(meta["state"], "CONFIRMED_OUTAGE")

    def test_dns_nxdomain_probe(self):
        res = probe_domain(
            "nonexistent-domain-998877665544.invalid", vertical="ecommerce", timeout=2.0
        )
        self.assertFalse(res.healthy)
        self.assertEqual(res.fault_code, "DNS_NXDOMAIN_OR_SERVFAIL")
        self.assertEqual(res.fault_severity, "CRITICAL")


if __name__ == "__main__":
    unittest.main()
