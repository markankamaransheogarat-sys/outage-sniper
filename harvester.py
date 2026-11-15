#!/usr/bin/env python3
"""
harvester.py: Multi-Vertical Commercial Target Harvester for outage-sniper.

Harvests high-value commercial domains where downtime = immediate cash burn:
  1. E-Mon.cc 340+ Direct Commercial Crypto Exchangers (1-request zero-ratelimit extraction with USD reserves)
  2. BestChange 640 Crypto Exchangers (with live status: Работает / Недоступен / Отключен / Неактивен + USD Reserves)
  3. E-Commerce, Online Schools (GetCourse/Tilda), High-Risk Payment Gateways & Digital Goods Stores
"""

from __future__ import annotations

import concurrent.futures
import re
from typing import Dict, List, Optional, Tuple

import requests

from outage_sniper import USER_AGENT, normalize_domain

EMON_EXCHANGERS_URL = "https://e-mon.cc/exchangers"
BESTCHANGE_LIST_URL = "https://www.bestchange.ru/list.html"
BESTCHANGE_CLICK_URL = "https://www.bestchange.ru/click.php?id={ex_id}"


def harvest_emon_targets(timeout: float = 12.0) -> List[Dict[str, str]]:
    """
    Extracts all ~340 commercial crypto exchangers directly from e-mon.cc/exchangers in a single HTTP request.
    Returns list of dicts with domain, name, slug, bc_status, reserve_usd, vertical.
    """
    headers = {"User-Agent": USER_AGENT}
    results: List[Dict[str, str]] = []
    seen = set()
    try:
        resp = requests.get(EMON_EXCHANGERS_URL, headers=headers, timeout=timeout)
        resp.raise_for_status()
        parts = resp.text.split('<span class="exchanger-info">')[1:]
        for p in parts:
            m_url = re.search(
                r'<a href="(https?://[^"]+)" target="_blank">([^<]+)</a>', p
            )
            if not m_url:
                continue
            raw_url, name = m_url.group(1), m_url.group(2).strip()
            dom = normalize_domain(raw_url)
            if not dom or dom in seen or "changenow.app.link" in dom:
                continue
            seen.add(dom)
            m_res = re.search(r"Резервы\s*</div>\s*<div[^>]*>\s*([^<\n]+)", p)
            m_st = re.search(r'<span class="exchanger-status[^"]*">\s*([^<\n]+)', p)
            reserve = m_res.group(1).strip() if m_res else "N/A"
            status = m_st.group(1).strip() if m_st else "Активен"
            slug = re.sub(r"[^a-z0-9-]", "", name.lower()) or dom.split(".")[0]
            results.append(
                {
                    "domain": dom,
                    "name": name,
                    "slug": slug,
                    "bc_status": status,
                    "reserve_usd": reserve,
                    "vertical": "crypto_exchanger",
                }
            )
    except Exception:
        pass
    return results


def fetch_bestchange_catalog(timeout: float = 12.0) -> List[Dict[str, str]]:
    """
    Parses BestChange's full table of ~640 commercial exchangers,
    extracting ex_id, slug, name, status (Работает / Недоступен / Отключен / Неактивен), and reserve_usd.
    """
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(BESTCHANGE_LIST_URL, headers=headers, timeout=timeout)
        if resp.status_code != 200:
            return []
    except Exception:
        return []

    rows = re.findall(r'<tr onclick="ccl\((\d+)\)">(.*?)</tr>', resp.text, re.S)
    catalog: List[Dict[str, str]] = []
    for ex_id, row_html in rows:
        m_slug = re.search(r'href="/([a-z0-9-]+)-exchanger\.html"', row_html)
        m_name = re.search(r'<div class="ca"[^>]*>([^<]+)</div>', row_html)
        m_st = re.search(r'<td class="bj[^"]*">([^<]+)</td>', row_html)
        m_res = re.search(r'<td class="ar arp">(\$[\d\s]+)</small>', row_html)

        slug = m_slug.group(1).strip() if m_slug else f"ex_{ex_id}"
        name = m_name.group(1).strip() if m_name else slug
        status = m_st.group(1).strip() if m_st else "Unknown"
        reserve = m_res.group(1).strip() if m_res else "N/A"

        catalog.append(
            {
                "ex_id": ex_id,
                "slug": slug,
                "name": name,
                "bc_status": status,
                "reserve_usd": reserve,
            }
        )
    return catalog


def resolve_bestchange_domain(ex_id: str, timeout: float = 6.0) -> Optional[str]:
    """Resolves a BestChange exchanger ID to its actual commercial domain via /click.php 302 Location."""
    headers = {
        "User-Agent": USER_AGENT,
        "Referer": BESTCHANGE_LIST_URL,
    }
    try:
        r = requests.get(
            BESTCHANGE_CLICK_URL.format(ex_id=ex_id),
            headers=headers,
            allow_redirects=False,
            timeout=timeout,
        )
        loc = r.headers.get("Location", "")
        if not loc and "location.replace" in r.text:
            m = re.search(r"location\.replace\(['\"]([^'\"]+)['\"]\)", r.text)
            if m:
                loc = m.group(1)
        if loc:
            dom = normalize_domain(loc)
            if dom and "bestchange" not in dom:
                return dom
    except Exception:
        pass
    return None


def harvest_bestchange_targets(
    max_targets: int = 40,
    prioritize_down: bool = True,
    workers: int = 8,
) -> List[Dict[str, str]]:
    """
    Harvests commercial exchanger domains from BestChange.
    When `prioritize_down=True`, resolves exchangers marked as
    'Недоступен', 'Отключен', or 'Неактивен' first, followed by active high-reserve exchangers.
    """
    catalog = fetch_bestchange_catalog()
    if not catalog:
        return []
    if prioritize_down:
        status_rank = {"Недоступен": 0, "Отключен": 1, "Неактивен": 2, "Работает": 3}
        catalog.sort(key=lambda x: status_rank.get(x["bc_status"], 4))

    selected = catalog[:max_targets]
    resolved: List[Dict[str, str]] = []

    def _resolve_one(item: Dict[str, str]) -> Optional[Dict[str, str]]:
        dom = resolve_bestchange_domain(item["ex_id"])
        if dom:
            out = dict(item)
            out["domain"] = dom
            out["vertical"] = "crypto_exchanger"
            return out
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for res in pool.map(_resolve_one, selected):
            if res:
                resolved.append(res)

    return resolved


# Curated multi-vertical commercial targets across E-Commerce, FinTech, Digital Marketplaces & Hosting
CURATED_COMMERCIAL_TARGETS: List[Tuple[str, str]] = [
    ("plati.market", "ecommerce"),
    ("ggsel.net", "ecommerce"),
    ("kupikod.com", "ecommerce"),
    ("steambalance.ru", "ecommerce"),
    ("funpay.com", "ecommerce"),
    ("cryptocloud.plus", "high_risk_pay"),
    ("cryptomus.com", "high_risk_pay"),
    ("heleket.com", "high_risk_pay"),
    ("lava.ru", "high_risk_pay"),
    ("aaio.so", "high_risk_pay"),
    ("nicepay.io", "high_risk_pay"),
    ("freekassa.com", "high_risk_pay"),
    ("proxy6.net", "saas_infra"),
    ("proxyline.net", "saas_infra"),
    ("astroproxy.com", "saas_infra"),
    ("aeza.net", "saas_infra"),
    ("vdsina.com", "saas_infra"),
    ("timeweb.cloud", "saas_infra"),
]
