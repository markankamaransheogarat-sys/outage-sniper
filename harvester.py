#!/usr/bin/env python3
"""
harvester.py: Massive Multi-Vertical Commercial Target Harvester for outage-sniper.

Harvests 2,000+ high-value commercial domains where downtime = immediate cash burn:
  1. E-Mon.cc: 340+ Direct Commercial Crypto Exchangers (with USD reserves & status)
  2. Pro-Obmen.ru: 290+ Commercial Crypto Exchangers (resolved via 302 /link/goexchange/<id> with RUB reserves)
  3. Kurs.Expert: 335+ Commercial Crypto Exchangers (direct slug-to-domain extraction)
  4. BestChange.ru: 640+ Crypto Exchangers catalog (prioritizing Недоступен / Отключен / Неактивен + top reserves)
  5. RapidDNS Commercial Clusters: 900+ E-Commerce stores (InSales, 1C-Bitrix), Online Schools (GetCourse), and Tilda businesses
  6. URLScan.io Search API: 800+ Commercial domains by tech stack (Bitrix, WooCommerce, DDoS-Guard, Qrator, .exchange, .shop, .market, .pay, .kassa)
  7. Curated High-Risk Payment Gateways, Digital Marketplaces & SaaS Infrastructure
"""

from __future__ import annotations

import concurrent.futures
import re
from typing import Dict, List, Optional, Tuple

import requests

from outage_sniper import USER_AGENT, normalize_domain

EMON_EXCHANGERS_URL = "https://e-mon.cc/exchangers"
PROOBMEN_LIST_URL = "https://pro-obmen.ru/obmenniki"
PROOBMEN_GO_URL = "https://pro-obmen.ru/link/goexchange/{eid}"
KURSEXPERT_LIST_URL = "https://kurs.expert/ru/obmennik.html"
BESTCHANGE_LIST_URL = "https://www.bestchange.ru/list.html"
BESTCHANGE_CLICK_URL = "https://www.bestchange.ru/click.php?id={ex_id}"

EXCLUDED_DOMAIN_SUBSTRINGS = (
    "dyn.user",
    "in-addr.arpa",
    "cloudflare",
    "google",
    "yandex",
    "w3.org",
    "vk.com",
    "github",
    "youtube",
    "t.me",
    "telegram",
    "bestchange",
    "kurs.expert",
    "e-mon.cc",
    "pro-obmen.ru",
    "urlscan",
    "rapiddns",
    "facebook.com",
    "twitter.com",
    "instagram.com",
    "apple.com",
    "microsoft.com",
    "amazonaws.com",
    "cloudfront.net",
    "googleapis.com",
    "gstatic.com",
    "doubleclick.net",
    "changenow.app.link",
    "tele.click",
    "bit.ly",
)

VALID_DOMAIN_RE = re.compile(r"^[a-z0-9][a-z0-9.-]{1,60}\.[a-z]{2,12}$")

KURSEXPERT_TLDS = {
    "com",
    "ru",
    "net",
    "org",
    "io",
    "pro",
    "cc",
    "me",
    "cash",
    "exchange",
    "online",
    "money",
    "top",
    "biz",
    "info",
    "xyz",
    "site",
    "store",
    "su",
    "co",
    "vip",
    "guru",
    "one",
    "group",
    "es",
    "eu",
    "in",
    "bz",
    "ws",
    "trade",
    "expert",
    "plus",
    "world",
    "club",
    "center",
    "digital",
    "finance",
    "capital",
    "pay",
    "market",
}


def is_clean_commercial_domain(dom: str) -> bool:
    if not dom or "." not in dom:
        return False
    if any(bad in dom for bad in EXCLUDED_DOMAIN_SUBSTRINGS):
        return False
    # Filter out noisy auto-generated staging/test subdomains from urlscan
    if dom.startswith(
        (
            "test.",
            "staging.",
            "autodiscover.",
            "pop.",
            "imap.",
            "smtp.",
            "mail.",
            "webmail.",
            "cpanel.",
            "whm.",
        )
    ):
        return False
    return bool(VALID_DOMAIN_RE.match(dom))


def harvest_emon_targets(timeout: float = 12.0) -> List[Dict[str, str]]:
    """
    1. Extracts ~343 commercial crypto exchangers directly from e-mon.cc/exchangers in a single HTTP request.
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
            if not is_clean_commercial_domain(dom) or dom in seen:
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


def harvest_proobmen_targets(
    workers: int = 24, timeout: float = 10.0
) -> List[Dict[str, str]]:
    """
    2. Extracts ~294 commercial crypto exchangers from pro-obmen.ru/obmenniki
    and resolves their direct domains via /link/goexchange/<eid> 302 redirects.
    """
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(PROOBMEN_LIST_URL, headers=headers, timeout=timeout)
        if resp.status_code != 200:
            return []
    except Exception:
        return []

    row_pattern = re.compile(
        r'<td data-eid="(\d+)">\s*<a[^>]*href="/([^"]+)">\s*([^<\n]+?)\s*</a>.*?<td>\d+</td>\s*<td>(\d+)\s*<span class="fa fa-rouble"',
        re.S,
    )
    entries = row_pattern.findall(resp.text)
    if not entries:
        entries = [
            (eid, slug, name.strip(), "0")
            for eid, slug, name in re.findall(
                r'<td data-eid="(\d+)">\s*<a[^>]*href="/([^"]+)">\s*([^<\n]+)',
                resp.text,
            )
        ]

    def _resolve(entry: Tuple[str, str, str, str]) -> Optional[Dict[str, str]]:
        eid, slug, name, rub_str = entry
        try:
            r = requests.get(
                PROOBMEN_GO_URL.format(eid=eid),
                headers=headers,
                allow_redirects=False,
                timeout=5.0,
            )
            loc = r.headers.get("Location", "")
            dom = normalize_domain(loc)
            if not is_clean_commercial_domain(dom):
                return None
            rub_val = int(rub_str) if rub_str.isdigit() else 0
            usd_approx = (
                f"${rub_val // 95:,}".replace(",", " ") if rub_val > 0 else "N/A"
            )
            return {
                "domain": dom,
                "name": name.strip(),
                "slug": slug.strip(),
                "bc_status": "Активен (Pro-Obmen)",
                "reserve_usd": usd_approx,
                "vertical": "crypto_exchanger",
            }
        except Exception:
            return None

    results: List[Dict[str, str]] = []
    seen = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for item in pool.map(_resolve, entries):
            if item and item["domain"] not in seen:
                seen.add(item["domain"])
                results.append(item)
    return results


def harvest_kursexpert_targets(timeout: float = 12.0) -> List[Dict[str, str]]:
    """
    3. Extracts ~337 direct commercial exchanger domains from kurs.expert/ru/obmennik.html.
    """
    headers = {"User-Agent": USER_AGENT}
    results: List[Dict[str, str]] = []
    seen = set()
    try:
        resp = requests.get(KURSEXPERT_LIST_URL, headers=headers, timeout=timeout)
        if resp.status_code != 200:
            return []
        slugs = set(re.findall(r"obmennik/([a-zA-Z0-9.-]+)/?", resp.text))
        for s in sorted(slugs):
            parts = s.lower().rsplit("-", 1)
            if len(parts) == 2 and parts[1] in KURSEXPERT_TLDS:
                dom = normalize_domain(f"{parts[0]}.{parts[1]}")
                if is_clean_commercial_domain(dom) and dom not in seen:
                    seen.add(dom)
                    results.append(
                        {
                            "domain": dom,
                            "name": parts[0].upper(),
                            "slug": parts[0],
                            "bc_status": "Каталог Kurs.Expert",
                            "reserve_usd": "crypto_exchanger",
                            "vertical": "crypto_exchanger",
                        }
                    )
    except Exception:
        pass
    return results


def fetch_bestchange_catalog(timeout: float = 12.0) -> List[Dict[str, str]]:
    """
    4. Parses BestChange's full table of ~640 commercial exchangers,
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
            if is_clean_commercial_domain(dom):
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


def harvest_rapiddns_commercial(workers: int = 10) -> List[Tuple[str, str]]:
    """
    5. Harvests 1,000+ active Russian/CIS commercial e-commerce stores (InSales, 1C-Bitrix),
    online schools (GetCourse), Tilda businesses, and exchanger subnets via RapidDNS.
    """
    rapid_queries = [
        ("subdomain/myinsales.ru", "ecommerce"),
        ("subdomain/getcourse.ru", "infobiz_school"),
        ("s/getcourse.ru", "infobiz_school"),
        ("s/myinsales.ru", "ecommerce"),
        ("s/tilda.ws", "ecommerce"),
        ("sameip/185.65.148.0/24", "ecommerce"),
        ("sameip/37.200.69.0/24", "ecommerce"),
        ("sameip/185.165.123.36", "ecommerce"),
        ("sameip/185.165.123.206", "ecommerce"),
        ("sameip/193.233.63.0/24", "crypto_exchanger"),
        ("sameip/185.71.67.0/24", "crypto_exchanger"),
        ("sameip/95.213.151.0/24", "ecommerce"),
        ("sameip/5.129.221.0/24", "ecommerce"),
        ("sameip/185.215.4.0/24", "ecommerce"),
        ("sameip/45.130.41.0/24", "crypto_exchanger"),
        ("sameip/91.227.34.0/24", "ecommerce"),
        ("sameip/87.236.16.0/24", "ecommerce"),
        ("sameip/77.222.40.0/24", "ecommerce"),
        ("sameip/77.222.56.0/24", "ecommerce"),
    ]
    headers = {"User-Agent": USER_AGENT}

    def _fetch(item: Tuple[str, str]) -> List[Tuple[str, str]]:
        path, vert = item
        out: List[Tuple[str, str]] = []
        try:
            r = requests.get(
                f"https://rapiddns.io/{path}?full=1", headers=headers, timeout=8.0
            )
            if r.status_code == 200:
                for raw in re.findall(
                    r"<td>([a-zA-Z0-9.-]+\.[a-z]{2,12})</td>", r.text
                ):
                    dom = normalize_domain(raw)
                    # Skip demo accounts on myinsales
                    if dom.startswith("demo") and "myinsales.ru" in dom:
                        continue
                    if is_clean_commercial_domain(dom):
                        out.append((dom, vert))
        except Exception:
            pass
        return out

    results: List[Tuple[str, str]] = []
    seen = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(_fetch, rapid_queries):
            for dom, vert in batch:
                if dom not in seen:
                    seen.add(dom)
                    results.append((dom, vert))
    return results


def harvest_urlscan_commercial(workers: int = 8) -> List[Tuple[str, str]]:
    """
    6. Harvests 800+ active commercial domains across URLScan.io Search API
    covering 1C-Bitrix, WooCommerce, crypto exchangers, online shops, payment gateways, and DDoS-Guard/Qrator clients.
    """
    queries = [
        ("page.url:bitrix", "ecommerce"),
        ("page.url:woocommerce", "ecommerce"),
        ("page.domain:exchange", "crypto_exchanger"),
        ("page.domain:shop", "ecommerce"),
        ("page.domain:market", "ecommerce"),
        ("page.domain:store", "ecommerce"),
        ("page.domain:cash", "crypto_exchanger"),
        ("page.domain:pay", "high_risk_pay"),
        ("page.domain:crypto", "crypto_exchanger"),
        ("page.domain:trade", "crypto_exchanger"),
        ("page.domain:kassa", "high_risk_pay"),
        ("page.domain:vpn", "saas_infra"),
        ("page.domain:proxy", "saas_infra"),
        ("page.domain:hosting", "saas_infra"),
        ("page.domain:swap", "crypto_exchanger"),
        ("page.domain:wallet", "crypto_exchanger"),
        ("page.server:ddos-guard", "ecommerce"),
        ("page.server:QRATOR", "ecommerce"),
        ("task.tags:ecommerce", "ecommerce"),
        ("task.tags:crypto", "crypto_exchanger"),
    ]
    headers = {"User-Agent": USER_AGENT}

    def _fetch(item: Tuple[str, str]) -> List[Tuple[str, str]]:
        q, vert = item
        out: List[Tuple[str, str]] = []
        try:
            r = requests.get(
                "https://urlscan.io/api/v1/search/",
                params={"q": q, "size": 100},
                headers=headers,
                timeout=7.0,
            )
            if r.status_code == 200:
                data = r.json()
                for row in data.get("results", []):
                    page = row.get("page", {})
                    raw = page.get("apexDomain") or page.get("domain", "")
                    dom = normalize_domain(raw)
                    if is_clean_commercial_domain(dom):
                        out.append((dom, vert))
        except Exception:
            pass
        return out

    results: List[Tuple[str, str]] = []
    seen = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(_fetch, queries):
            for dom, vert in batch:
                if dom not in seen:
                    seen.add(dom)
                    results.append((dom, vert))
    return results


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


def harvest_all_commercial_targets() -> Tuple[
    List[Tuple[str, str]],
    Dict[str, Dict[str, str]],
    Dict[str, str],
    Dict[str, int],
]:
    """
    Runs all 7 harvesters in parallel/sequence and returns:
      - target_tuples: deduplicated list of (domain, vertical)
      - meta_by_domain: dict of rich metadata (reserve_usd, bc_status, name, slug)
      - slug_map: dict of domain -> exchanger slug
      - stats: count of domains harvested per source
    """
    emon_items = harvest_emon_targets()
    proobmen_items = harvest_proobmen_targets(workers=24)
    kursexpert_items = harvest_kursexpert_targets()
    bc_items = harvest_bestchange_targets(
        max_targets=35, prioritize_down=True, workers=8
    )
    rapid_items = harvest_rapiddns_commercial(workers=10)
    urlscan_items = harvest_urlscan_commercial(workers=8)

    stats = {
        "e_mon": len(emon_items),
        "pro_obmen": len(proobmen_items),
        "kurs_expert": len(kursexpert_items),
        "bestchange": len(bc_items),
        "rapiddns": len(rapid_items),
        "urlscan": len(urlscan_items),
        "curated": len(CURATED_COMMERCIAL_TARGETS),
    }

    meta_by_domain: Dict[str, Dict[str, str]] = {}
    slug_map: Dict[str, str] = {}
    target_tuples: List[Tuple[str, str]] = []
    seen = set()

    # Order of priority for rich metadata: BestChange -> E-Mon -> Pro-Obmen -> Kurs.Expert
    for item in kursexpert_items + proobmen_items + emon_items + bc_items:
        dom = normalize_domain(item["domain"])
        if not is_clean_commercial_domain(dom):
            continue
        # Merge metadata so we keep real USD/RUB reserves if present
        existing = meta_by_domain.get(dom, {})
        merged = dict(existing)
        for k, v in item.items():
            if v and (
                k not in merged
                or merged[k] in ("N/A", "crypto_exchanger", "Unknown", "")
            ):
                merged[k] = v
        meta_by_domain[dom] = merged
        if merged.get("slug"):
            slug_map[dom] = merged["slug"]
        if dom not in seen:
            seen.add(dom)
            target_tuples.append((dom, item.get("vertical", "crypto_exchanger")))

    for raw_dom, vert in CURATED_COMMERCIAL_TARGETS + rapid_items + urlscan_items:
        dom = normalize_domain(raw_dom)
        if is_clean_commercial_domain(dom) and dom not in seen:
            seen.add(dom)
            target_tuples.append((dom, vert))

    stats["total_unique"] = len(target_tuples)
    return target_tuples, meta_by_domain, slug_map, stats
