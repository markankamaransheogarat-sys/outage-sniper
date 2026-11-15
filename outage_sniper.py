#!/usr/bin/env python3
"""
outage-sniper: Real-Time B2B Outage & Revenue-Leak Lead Sniper.

7-Layer Deep Diagnostic Engine:
  L1: DNS Resolution (NXDOMAIN / SERVFAIL / Timeout)
  L2: Raw TCP + TLS X.509 Certificate Forensics (Expired, Expiring Soon, Hostname Mismatch, Untrusted Chain, DPI Reset)
  L3: HTTP Upstream & CDN Edge Status (Cloudflare 520-526, Nginx/Envoy 500/502/503/504, Hosting Billing Suspension)
  L4: Silent "Soft-500" Crash Detector on HTTP 200 (SQLSTATE/MySQL/Postgres/Bitrix DB crashes, Redis crash, PHP Fatal, White Screen)
  L5: Payment Gateway & Ad-Spend Pixel Fingerprinting (YooKassa, CloudPayments, Robokassa, T-Pay, CryptoCloud, Cryptomus, Heleket, Lava)
  L6: Pre-Outage Contact Vault (Telegram @handles, WhatsApp, Email, Phone extraction + multi-page/mirror fallback)
  L7: Double-Tap Confirmation State Machine, EV Lead Scorer (0-100), and Turnkey + Affiliate Pitch Generator
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import socket
import sqlite3
import ssl
import subprocess
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "sniper.db"
PARTNERS_PATH = BASE_DIR / "partner_offers.json"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Ignored Telegram paths that are not owner/support handles
TG_IGNORED_HANDLES = {
    "share",
    "iv",
    "joinchat",
    "addstickers",
    "addlist",
    "addtheme",
    "proxy",
    "socks",
    "setlanguage",
    "confirmphone",
    "login",
    "dl",
    "telegram",
    "durov",
    "botfather",
    "kursexpertbot",
    "bestchange",
}

# Ignored email domains/suffixes
EMAIL_IGNORED_DOMAINS = {
    "example.com",
    "domain.com",
    "yoursite.com",
    "email.com",
    "sentry.io",
    "wixpress.com",
    "w3.org",
    "schema.org",
}

# Payment Gateway Signatures
PAYMENT_SIGNATURES: Dict[str, List[str]] = {
    "YooKassa": ["yookassa.ru", "yoomoney.ru", "kassa.yandex.ru", "checkout.yookassa"],
    "CloudPayments": ["cloudpayments.ru", "widget.cloudpayments", "cp.CloudPayments"],
    "Robokassa": ["robokassa.ru", "auth.robokassa.ru", "MerchantLogin"],
    "Prodamus": ["prodamus.ru", "payform.ru", "prodamus"],
    "T-Pay (Tinkoff)": [
        "securepay.tinkoff.ru",
        "acquiring.tinkoff",
        "tpay.tbank.ru",
        "pay.tbank.ru",
    ],
    "PayAnyWay": ["payanyway.ru", "moneta.ru"],
    "CryptoCloud": ["cryptocloud.plus", "pay.cryptocloud"],
    "Cryptomus": ["cryptomus.com", "pay.cryptomus"],
    "Heleket": ["heleket.com", "pay.heleket"],
    "Lava": ["lava.ru", "lava.top", "api.lava.ru"],
    "FreeKassa": ["freekassa.ru", "fkwallet.io", "pay.freekassa", "freekassa.com"],
    "PayPalych": ["paypalych.com", "pally.info"],
    "AAIO": ["aaio.so", "aaio.io"],
    "NicePay": ["nicepay.io"],
    "Stripe": ["js.stripe.com", "checkout.stripe.com"],
}

# Ad Spend / Marketing Pixel Signatures
AD_PIXEL_SIGNATURES: Dict[str, List[str]] = {
    "Yandex.Metrika": ["mc.yandex.ru/metrika", "ym(", "yaCounter"],
    "VK Pixel": ["vk.com/rtrg", "VK.Retargeting"],
    "Google Tag Manager": ["googletagmanager.com/gtm.js", "gtag("],
    "Top.Mail.Ru": ["top-fwz1.mail.ru", "_tmr.push"],
    "Facebook Pixel": ["connect.facebook.net", "fbq("],
}

# CMS / Platform Signatures
CMS_SIGNATURES: Dict[str, List[str]] = {
    "GetCourse": ["getcourse.ru", "gc-main-content", "window.accountUserId"],
    "Tilda": ["tildacdn.com", "tilda-blocks", "t-records"],
    "1C-Bitrix": ["/bitrix/js/", "/bitrix/templates/", "BX.setJSList"],
    "InSales": ["insales.ru", "myinsales.ru", "assets.insales"],
    "WooCommerce": ["woocommerce", "wp-content/plugins/woocommerce", "wc-ajax"],
    "Shopify": ["cdn.shopify.com", "Shopify.theme"],
    "PremiumExchanger": [
        "premiumexchanger",
        "wp-content/themes/exchanger",
        "/exchange-",
    ],
    "BoxExchanger": ["boxexchanger", "_nuxt", "api/exchange"],
}

# Soft-500 (HTTP 200 with fatal crash on screen) Signatures
SOFT_500_SIGNATURES: List[Tuple[str, str, str]] = [
    (
        "DB_CONNECTION_CRASH",
        r"Error establishing a database connection",
        "Отвал подключения к базе данных (WordPress/MySQL)",
    ),
    (
        "DB_CONNECTION_CRASH",
        r"SQLSTATE\[HY000\]\s*\[\d+\]",
        "Фатальная ошибка подключения БД (PDO SQLSTATE[HY000])",
    ),
    (
        "DB_CONNECTION_CRASH",
        r"(?:SQLSTATE|mysqli?|PDOException|OperationalError|FATAL:|Warning:)[^\n]{0,90}Too many connections",
        "Переполнение пула коннектов к БД (Too many connections)",
    ),
    (
        "BITRIX_DB_CRASH",
        r"DB query error\. Please try later|Ошибка подключения к базе данных",
        "Авария базы данных 1C-Bitrix на продакшне",
    ),
    (
        "MYSQL_FATAL_CRASH",
        r"mysqli_connect\(\):|MySQL server has gone away|Can't connect to local MySQL server",
        "Падение MySQL-сервера (MySQL server has gone away)",
    ),
    (
        "POSTGRES_FATAL_CRASH",
        r"FATAL:\s+remaining connection slots are reserved|pg_connect\(\):",
        "Переполнение слотов подключения PostgreSQL",
    ),
    (
        "REDIS_CRASH",
        r"RedisException|Connection refused \[tcp://127\.0\.0\.1:6379\]|MISCONF Redis is configured to save RDB",
        "Отвал Redis / переполнение диска под RDB-снапшоты",
    ),
    (
        "PHP_FATAL_CRASH",
        r"<b>Fatal error</b>:\s+Uncaught\s+[A-Za-z0-9_\\]+",
        "Необработанный PHP Fatal Error на главной странице",
    ),
    (
        "NEXTJS_RUNTIME_CRASH",
        r"Application error: a client-side exception has occurred",
        "Краш клиентского бандла Next.js (React Runtime Exception)",
    ),
    (
        "LARAVEL_SYMFONY_CRASH",
        r"Whoops, looks like something went wrong|Symfony\\Component\\HttpKernel",
        "Необработанное исключение Laravel/Symfony в продакшне",
    ),
]

# Hosting Suspended / Domain Parked Signatures
SUSPENDED_SIGNATURES: List[Tuple[str, str, str]] = [
    (
        "HOSTING_SUSPENDED",
        r"cgi-sys/suspendedpage\.cgi|This Account Has Been Suspended",
        "Аккаунт хостинга заморожен (Account Suspended)",
    ),
    (
        "HOSTING_SUSPENDED",
        r"Работа сайта временно приостановлена|Аккаунт заблокирован|Хостинг не оплачен",
        "Сайт отключён хостинг-провайдером (неоплата / превышение лимитов)",
    ),
    (
        "DOMAIN_EXPIRED_PARKED",
        r"Срок регистрации домена истек|Домен не прилинкован к директории|Domain is parked",
        "Истёк срок делегирования домена или слетела привязка DNS",
    ),
]


@dataclass
class CertForensics:
    ok: bool = False
    error_code: Optional[str] = None
    error_detail: Optional[str] = None
    days_left: Optional[float] = None
    not_after_iso: Optional[str] = None
    issuer: Optional[str] = None
    subject_cn: Optional[str] = None


@dataclass
class ProbeResult:
    domain: str
    vertical: str = "commercial"
    checked_at: str = ""
    healthy: bool = True
    fault_code: str = "OK"
    fault_severity: str = "NONE"  # CRITICAL, HIGH, MEDIUM, NONE
    fault_summary: str = "Работает штатно"
    http_status: int = 0
    latency_ms: int = 0
    ip_address: str = ""
    ssl_days_left: Optional[float] = None
    ssl_not_after: Optional[str] = None
    ssl_issuer: Optional[str] = None
    curl_evidence: str = ""
    tg_contacts: List[str] = field(default_factory=list)
    vk_contacts: List[str] = field(default_factory=list)
    emails: List[str] = field(default_factory=list)
    phones: List[str] = field(default_factory=list)
    payment_gateways: List[str] = field(default_factory=list)
    ad_pixels: List[str] = field(default_factory=list)
    cms_stack: List[str] = field(default_factory=list)
    ev_score: int = 0
    pitch_message: str = ""


def normalize_domain(raw: str) -> str:
    raw = raw.strip().lower()
    if not raw:
        return ""
    if "://" not in raw:
        raw = "https://" + raw
    parsed = urlparse(raw)
    host = parsed.netloc or parsed.path.split("/")[0]
    host = host.split(":")[0].strip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def extract_contacts_and_stack(html: str, domain: str = "") -> Dict[str, List[str]]:
    """Extracts Telegram handles, emails, phones, payment gateways, ad pixels, and CMS stack from HTML."""
    tg_set = set()
    # Match t.me/<handle>, telegram.me/<handle>, tg://resolve?domain=<handle>
    for m in re.finditer(
        r"(?:https?://(?:www\.)?(?:t\.me|telegram\.me|telegram\.org)/|tg://resolve\?domain=)([a-zA-Z0-9_]{4,32})",
        html,
        re.IGNORECASE,
    ):
        handle = m.group(1).strip("_")
        if handle.lower() not in TG_IGNORED_HANDLES and not handle.lower().startswith(
            "joinchat"
        ):
            tg_set.add(f"@{handle}")

    # VK links (vk.com/<slug>, vk.ru/<slug>)
    vk_set = set()
    vk_ignored = {
        "share.php",
        "rtrg",
        "video",
        "photo",
        "wall",
        "app",
        "dev",
        "about",
        "support",
        "login",
        "feed",
        "im",
    }
    for m in re.finditer(
        r"https?://(?:www\.|m\.)?(?:vk\.com|vk\.ru)/([a-zA-Z0-9_.]{3,40})",
        html,
        re.IGNORECASE,
    ):
        vk_slug = m.group(1).strip("/")
        if vk_slug.lower() not in vk_ignored and not vk_slug.lower().startswith(
            ("share", "widget", "js")
        ):
            vk_set.add(f"https://vk.com/{vk_slug}")

    # Emails
    email_set = set()
    for m in re.finditer(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,10}", html):
        em = m.group(0).lower()
        dom = em.split("@")[-1]
        if dom not in EMAIL_IGNORED_DOMAINS and not em.endswith(
            (".png", ".jpg", ".svg", ".webp", ".gif", ".js", ".css")
        ):
            email_set.add(em)

    # Phones (RU / International)
    phone_set = set()
    for m in re.finditer(
        r"(?:tel:|href=[\"\']tel:)([+\d\-\(\)\s]{9,20})", html, re.IGNORECASE
    ):
        cleaned = re.sub(r"[^\d+]", "", m.group(1))
        if 10 <= len(cleaned) <= 15:
            phone_set.add(cleaned)

    html_lower = html.lower()
    gateways = [
        name
        for name, patterns in PAYMENT_SIGNATURES.items()
        if any(p.lower() in html_lower for p in patterns)
    ]
    pixels = [
        name
        for name, patterns in AD_PIXEL_SIGNATURES.items()
        if any(p.lower() in html_lower for p in patterns)
    ]
    cms = [
        name
        for name, patterns in CMS_SIGNATURES.items()
        if any(p.lower() in html_lower for p in patterns)
    ]

    # Sort TG contacts so support/admin/operator handles appear first
    def tg_priority(h: str) -> Tuple[int, str]:
        hl = h.lower()
        if any(
            k in hl
            for k in (
                "sup",
                "help",
                "admin",
                "oper",
                "manag",
                "exch",
                "obmen",
                "pay",
                "owner",
            )
        ):
            return (0, h)
        if not hl.endswith("bot"):
            return (1, h)
        return (2, h)

    return {
        "tg_contacts": sorted(tg_set, key=tg_priority)[:8],
        "vk_contacts": sorted(vk_set)[:4],
        "emails": sorted(email_set)[:5],
        "phones": sorted(phone_set)[:5],
        "payment_gateways": sorted(gateways),
        "ad_pixels": sorted(pixels),
        "cms_stack": sorted(cms),
    }


def resolve_fallback_contacts(
    domain: str, slug: str = "", timeout: float = 4.0
) -> Dict[str, List[str]]:
    """
    Active OSINT Fallback Contact Resolver:
    When a target website is ALREADY down (502 / 522 / DNS dead / Connection Refused) and its HTML cannot be scraped,
    this resolver recovers the owner/support Telegram @handles and emails via:
      1. Direct Telegram profile probe (https://t.me/<stem> & https://t.me/<slug>) + parsing their Telegram bio for @support handles
      2. BestChange exchanger profile/review page admin replies (if slug is known)
    """
    tg_found = set()
    email_found = set()
    stem = domain.split(".")[0].replace("-", "")
    dom_underscore = domain.replace(".", "_").replace("-", "_")
    candidates = []
    for c in (
        slug.replace("-", ""),
        slug.replace("-", "_"),
        stem,
        dom_underscore,
        f"{stem}_support",
        f"{stem}support",
        f"{stem}_bot",
    ):
        if c and len(c) >= 4 and c not in candidates:
            candidates.append(c)

    headers = {"User-Agent": USER_AGENT}
    session = requests.Session()
    session.headers.update(headers)

    for cand in candidates[:5]:
        try:
            r = session.get(f"https://t.me/{cand}", timeout=timeout)
            if r.status_code == 200 and 'class="tgme_page_title"' in r.text:
                m_title = re.search(
                    r'<div class="tgme_page_title"><span[^>]*>([^<]+)</span>', r.text
                )
                m_desc = re.search(
                    r'<div class="tgme_page_description[^>]*>(.*?)</div>', r.text, re.S
                )
                title_txt = (m_title.group(1) if m_title else "").lower()
                desc_txt = re.sub(r"<[^>]+>", " ", m_desc.group(1) if m_desc else "")
                combined = f"{title_txt} {desc_txt.lower()}"
                # Strict relevance confirmation:
                # Either the Telegram bio/title explicitly mentions the full domain/underscore-domain,
                # OR it mentions a commercial/exchange/support keyword alongside the brand name.
                has_exact_domain = (
                    domain.lower() in combined or dom_underscore.lower() in combined
                )
                has_business_kw = any(
                    k in combined
                    for k in (
                        "обмен",
                        "exchang",
                        "support",
                        "поддерж",
                        "менеджер",
                        "manager",
                        "official",
                        "официал",
                        "сервис",
                        "крипт",
                        "crypto",
                        "касс",
                        "оплат",
                        "магазин",
                    )
                )
                if has_exact_domain or (
                    has_business_kw
                    and (stem.lower() in combined or slug.lower() in combined)
                ):
                    tg_found.add(f"@{cand}")
                    for m_bio_tg in re.finditer(r"@([a-zA-Z0-9_]{4,32})", desc_txt):
                        h = m_bio_tg.group(1)
                        if h.lower() not in TG_IGNORED_HANDLES:
                            tg_found.add(f"@{h}")
                    for m_bio_em in re.finditer(
                        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,10}", desc_txt
                    ):
                        email_found.add(m_bio_em.group(0).lower())
        except Exception:
            pass

    if slug:
        try:
            rbc = session.get(
                f"https://www.bestchange.ru/{slug}-exchanger.html", timeout=timeout
            )
            if rbc.status_code == 200:
                for m_em in re.finditer(
                    r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,10}", rbc.text
                ):
                    em = m_em.group(0).lower()
                    if not any(
                        x in em for x in ("bestchange", "example.com", "w3.org")
                    ):
                        email_found.add(em)
                for m_tg in re.finditer(
                    r"(?:t\.me/|telegram\.me/)([a-zA-Z0-9_]{4,32})", rbc.text
                ):
                    h = m_tg.group(1)
                    if h.lower() not in TG_IGNORED_HANDLES:
                        tg_found.add(f"@{h}")
        except Exception:
            pass

    if not email_found:
        email_found.add(f"support@{domain}")

    return {
        "tg_contacts": sorted(tg_found)[:6],
        "emails": sorted(email_found)[:4],
    }


def inspect_tls_certificate(domain: str, timeout: float = 5.0) -> CertForensics:
    """
    Layer 2: Connects to port 443 and performs deep X.509 forensics.
    If standard verification fails, retrieves the raw DER certificate via unverified SSL socket
    and decodes its exact expiration date and issuer via openssl.
    """
    now = dt.datetime.now(dt.timezone.utc)

    # Step 1: Try strict verified TLS connection
    strict_ctx = ssl.create_default_context()
    try:
        with socket.create_connection((domain, 443), timeout=timeout) as sock:
            with strict_ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                not_after_str = cert.get("notAfter", "")
                days_left = None
                not_after_iso = None
                if not_after_str:
                    exp_dt = dt.datetime.strptime(
                        not_after_str, "%b %d %H:%M:%S %Y %Z"
                    ).replace(tzinfo=dt.timezone.utc)
                    days_left = round((exp_dt - now).total_seconds() / 86400.0, 2)
                    not_after_iso = exp_dt.strftime("%Y-%m-%d %H:%M UTC")
                issuer_parts = dict(x[0] for x in cert.get("issuer", []))
                subject_parts = dict(x[0] for x in cert.get("subject", []))
                issuer = (
                    issuer_parts.get("organizationName")
                    or issuer_parts.get("commonName")
                    or "Unknown CA"
                )
                subject_cn = subject_parts.get("commonName") or domain

                if days_left is not None and days_left < 0:
                    return CertForensics(
                        ok=False,
                        error_code="SSL_EXPIRED",
                        error_detail=f"TLS-сертификат истёк {abs(days_left):.1f} дн. назад ({not_after_iso})",
                        days_left=days_left,
                        not_after_iso=not_after_iso,
                        issuer=issuer,
                        subject_cn=subject_cn,
                    )
                if days_left is not None and days_left <= 14.0:
                    return CertForensics(
                        ok=True,
                        error_code="SSL_EXPIRING_SOON",
                        error_detail=f"TLS-сертификат истекает через {days_left:.1f} дн. ({not_after_iso}) — сбой автопродления certbot/ACME (норма обновления — за 30 дней)",
                        days_left=days_left,
                        not_after_iso=not_after_iso,
                        issuer=issuer,
                        subject_cn=subject_cn,
                    )
                return CertForensics(
                    ok=True,
                    days_left=days_left,
                    not_after_iso=not_after_iso,
                    issuer=issuer,
                    subject_cn=subject_cn,
                )
    except ssl.SSLCertVerificationError as verify_err:
        # Step 2: Unverified inspection to extract exact expiration date / mismatch reason from broken cert
        reason_msg = str(verify_err)
        unverified_ctx = ssl._create_unverified_context()
        days_left = None
        not_after_iso = None
        issuer = "Unknown"
        subject_cn = domain
        try:
            with socket.create_connection((domain, 443), timeout=timeout) as sock2:
                with unverified_ctx.wrap_socket(
                    sock2, server_hostname=domain
                ) as ssock2:
                    der_bytes = ssock2.getpeercert(binary_form=True)
                    if der_bytes:
                        pem_str = ssl.DER_cert_to_PEM_cert(der_bytes)
                        proc = subprocess.run(
                            [
                                "openssl",
                                "x509",
                                "-noout",
                                "-enddate",
                                "-issuer",
                                "-subject",
                            ],
                            input=pem_str.encode("utf-8"),
                            capture_output=True,
                            timeout=3,
                        )
                        out = proc.stdout.decode("utf-8", errors="ignore")
                        m_end = re.search(r"notAfter=(.+)", out)
                        if m_end:
                            raw_date = m_end.group(1).strip()
                            exp_dt = dt.datetime.strptime(
                                raw_date, "%b %d %H:%M:%S %Y %Z"
                            ).replace(tzinfo=dt.timezone.utc)
                            days_left = round(
                                (exp_dt - now).total_seconds() / 86400.0, 2
                            )
                            not_after_iso = exp_dt.strftime("%Y-%m-%d %H:%M UTC")
                        m_iss = re.search(
                            r"issuer=.*?(?:O\s*=\s*([^,\n/]+)|CN\s*=\s*([^,\n/]+))", out
                        )
                        if m_iss:
                            issuer = (m_iss.group(1) or m_iss.group(2) or "").strip()
                        m_sub = re.search(r"subject=.*?CN\s*=\s*([^,\n/]+)", out)
                        if m_sub:
                            subject_cn = m_sub.group(1).strip()
        except Exception:
            pass

        if (
            days_left is not None and days_left < 0
        ) or "certificate has expired" in reason_msg.lower():
            # Ignore ancient dummy certificates (>120 days old, e.g., 2016 SpaceWeb shared-hosting default cert)
            if days_left is not None and days_left < -120.0:
                return CertForensics(
                    ok=True,
                    days_left=days_left,
                    not_after_iso=not_after_iso,
                    issuer=issuer,
                    subject_cn=subject_cn,
                )
            exp_desc = (
                f" ({not_after_iso}, просрочен на {abs(days_left):.1f} дн.)"
                if days_left is not None
                else ""
            )
            return CertForensics(
                ok=False,
                error_code="SSL_EXPIRED",
                error_detail=f"Истёк SSL-сертификат{exp_desc} — браузеры блокируют вход красным экраном",
                days_left=days_left,
                not_after_iso=not_after_iso,
                issuer=issuer,
                subject_cn=subject_cn,
            )
        if (
            "hostname mismatch" in reason_msg.lower()
            or "doesn't match" in reason_msg.lower()
            or "ip address mismatch" in reason_msg.lower()
        ):
            # Ignore parked domains or default shared-hosting wildcard certs
            parked_certs = (
                "icedns.is",
                "hostdns",
                "sedoparking",
                "parking",
                "reg.ru",
                "sweb.ru",
                "beget.com",
                "timeweb",
                "tilda.ws",
                "myinsales.ru",
                "insales.ru",
                "bitrix24",
                "localhost",
            )
            if any(pk in subject_cn.lower() for pk in parked_certs):
                return CertForensics(
                    ok=True,
                    days_left=days_left,
                    not_after_iso=not_after_iso,
                    issuer=issuer,
                    subject_cn=subject_cn,
                )
            return CertForensics(
                ok=False,
                error_code="SSL_HOSTNAME_MISMATCH",
                error_detail=f"Неверный SSL-сертификат (выдан для '{subject_cn}' вместо '{domain}') — клиенты видят ошибку безопасности",
                days_left=days_left,
                not_after_iso=not_after_iso,
                issuer=issuer,
                subject_cn=subject_cn,
            )
        return CertForensics(
            ok=False,
            error_code="SSL_CHAIN_BROKEN",
            error_detail=f"Сломана цепочка доверия / самоподписанный SSL ({reason_msg[:110]})",
            days_left=days_left,
            not_after_iso=not_after_iso,
            issuer=issuer,
            subject_cn=subject_cn,
        )
    except (ConnectionResetError, ssl.SSLEOFError, ssl.SSLError) as ssl_err:
        return CertForensics(
            ok=False,
            error_code="TLS_HANDSHAKE_RESET",
            error_detail=f"Обрыв TLS-рукопожатия на 443 порту ({type(ssl_err).__name__}: {str(ssl_err)[:90]})",
        )
    except (socket.timeout, TimeoutError):
        return CertForensics(
            ok=False,
            error_code="TCP_443_TIMEOUT",
            error_detail="Таймаут подключения к порту 443 (сервер висит или дропает пакеты)",
        )
    except ConnectionRefusedError:
        return CertForensics(
            ok=False,
            error_code="TCP_443_REFUSED",
            error_detail="Порт 443 закрыт (Connection Refused — упал nginx / веб-сервер)",
        )
    except Exception as exc:
        return CertForensics(
            ok=False,
            error_code="TLS_CONNECT_ERROR",
            error_detail=f"Ошибка подключения TLS: {type(exc).__name__}: {str(exc)[:90]}",
        )


def compute_ev_score(res: ProbeResult) -> int:
    """Computes Expected Value (0-100) of the outage lead based on contact availability, monetization vertical, and severity."""
    if res.healthy and res.fault_code == "OK":
        return 0
    score = 0
    # Severity base score
    if res.fault_severity == "CRITICAL":
        score += 35
    elif res.fault_severity == "HIGH":
        score += 25
    elif res.fault_severity == "MEDIUM":
        score += 15

    # Contact reachability bonus
    if res.tg_contacts:
        score += 35
    elif res.emails or res.phones:
        score += 18

    # Commercial vertical & active cash-flow signals
    if res.vertical in ("crypto_exchanger", "high_risk_pay", "ecommerce", "infobiz"):
        score += 15
    if res.payment_gateways:
        score += 10
    if res.ad_pixels:
        score += 5

    return min(100, score)


def build_pitch_message(res: ProbeResult, partners: dict) -> str:
    """Builds a concise, non-spammy, high-converting senior DevOps alert + partner offer in Russian."""
    if res.healthy and res.fault_code == "OK":
        return ""

    msk_now = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).strftime(
        "%H:%M МСК (%d.%m)"
    )
    tg_target = (
        res.tg_contacts[0]
        if res.tg_contacts
        else (res.emails[0] if res.emails else "Контакт владельца")
    )
    pay_note = (
        f" (подключены: {', '.join(res.payment_gateways)})"
        if res.payment_gateways
        else ""
    )
    ad_note = (
        f", активны рекламные счётчики ({', '.join(res.ad_pixels)}) — рекламный трафик сейчас уходит в отказ"
        if res.ad_pixels
        else ""
    )

    proxy_line = partners.get("proxy_network", {}).get("pitch_line", "")
    pay_line = partners.get("payment_backup", {}).get("pitch_line", "")

    if res.fault_code == "SSL_EXPIRING_SOON":
        return (
            f"⚡️ [Предупреждение для админа {res.domain} | {tg_target}]\n"
            f"Привет! Обратил внимание, что у вас на {res.domain}{pay_note} через {res.ssl_days_left:.1f} дн. ({res.ssl_not_after}) "
            f"истекает TLS-сертификат ({res.ssl_issuer}), а автопродление (certbot/ACME) его не обновило.\n\n"
            f"Когда срок выйдет, браузеры повесят красный экран «Подключение не защищено» и оплата встанет.\n"
            f"Лог проверки:\n`{res.curl_evidence}`\n\n"
            f"Могу за 15 минут починить автовыпуск сертификата и поставить домен на ежеминутный радар (оплата строго по факту проверки).\n"
            f"Если проблема с оплатой зарубежного хостинга/Cloudflare — вот бот для моментального выпуска карт Visa/MC: {pay_line}"
        )

    return (
        f"🚨 [СРОЧНЫЙ ИНЦИДЕНТ: {res.domain} | Контакт: {tg_target}]\n"
        f"Привет! У вас прямо сейчас (зафиксировано в {msk_now}) авария на сайте https://{res.domain}{pay_note}{ad_note}:\n\n"
        f"• Код сбоя: {res.fault_code}\n"
        f"• Диагноз: {res.fault_summary}\n"
        f"• Технический дамп:\n`{res.curl_evidence}`\n\n"
        f"Я системный инженер — вижу точную причину снаружи. Могу подключиться прямо сейчас и поднять сайт/кассу под ключ за 15–20 минут (оплата по факту, когда всё снова работает).\n\n"
        f"Либо если нужно быстро перекинуть ноду/прокси самостоятельно:\n"
        f"• {proxy_line}\n"
        f"• {pay_line}"
    )


def probe_domain(
    domain: str,
    vertical: str = "commercial",
    cached_meta: Optional[dict] = None,
    partners: Optional[dict] = None,
    timeout: float = 5.0,
    slug: str = "",
    run_osint_fallback: bool = True,
) -> ProbeResult:
    """Executes the full 7-Layer diagnostic probe against a single commercial domain."""
    domain = normalize_domain(domain)
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = ProbeResult(domain=domain, vertical=vertical, checked_at=now_iso)

    if cached_meta:
        res.tg_contacts = list(cached_meta.get("tg_contacts", []))
        res.vk_contacts = list(cached_meta.get("vk_contacts", []))
        res.emails = list(cached_meta.get("emails", []))
        res.phones = list(cached_meta.get("phones", []))
        res.payment_gateways = list(cached_meta.get("payment_gateways", []))
        res.ad_pixels = list(cached_meta.get("ad_pixels", []))
        res.cms_stack = list(cached_meta.get("cms_stack", []))

    t0 = time.monotonic()

    # Layer 1: DNS Check
    try:
        infos = socket.getaddrinfo(domain, 443, proto=socket.IPPROTO_TCP)
        res.ip_address = infos[0][4][0] if infos else ""
    except socket.gaierror as dns_err:
        res.latency_ms = int((time.monotonic() - t0) * 1000)
        res.healthy = False
        res.fault_code = "DNS_NXDOMAIN_OR_SERVFAIL"
        res.fault_severity = "CRITICAL"
        res.fault_summary = f"Домен {domain} перестал резолвиться по DNS ({dns_err}) — слетели NS-записи или домен снят с делегирования"
        res.curl_evidence = f"$ host {domain} -> NXDOMAIN / SERVFAIL ({dns_err})"
        if run_osint_fallback and not res.tg_contacts:
            fb = resolve_fallback_contacts(domain, slug=slug)
            res.tg_contacts = sorted(set(res.tg_contacts) | set(fb["tg_contacts"]))[:8]
            res.emails = sorted(set(res.emails) | set(fb["emails"]))[:5]
        res.ev_score = compute_ev_score(res)
        res.pitch_message = build_pitch_message(res, partners or {})
        return res

    # Layer 2: TLS Certificate Forensics
    cert_info = inspect_tls_certificate(domain, timeout=min(timeout, 3.8))
    res.ssl_days_left = cert_info.days_left
    res.ssl_not_after = cert_info.not_after_iso
    res.ssl_issuer = cert_info.issuer

    # Layer 3 & 4: HTTP Request (performed with verify=False so we can still scrape contacts & HTTP status even if SSL is broken!)
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        }
    )
    html_body = ""
    final_url = f"https://{domain}/"
    http_err_str = None

    try:
        resp = session.get(
            final_url, timeout=timeout, verify=False, allow_redirects=True
        )
        res.http_status = resp.status_code
        res.latency_ms = int((time.monotonic() - t0) * 1000)
        html_body = resp.text or ""
        final_url = resp.url
    except Exception as http_exc:
        res.latency_ms = int((time.monotonic() - t0) * 1000)
        http_err_str = f"{type(http_exc).__name__}: {str(http_exc)[:100]}"

    # Extract contacts & tech stack if we got any HTML
    if html_body:
        extracted = extract_contacts_and_stack(html_body, domain)
        res.tg_contacts = sorted(set(res.tg_contacts) | set(extracted["tg_contacts"]))[
            :8
        ]
        res.vk_contacts = sorted(
            set(res.vk_contacts) | set(extracted.get("vk_contacts", []))
        )[:4]
        res.emails = sorted(set(res.emails) | set(extracted["emails"]))[:5]
        res.phones = sorted(set(res.phones) | set(extracted["phones"]))[:5]
        res.payment_gateways = sorted(
            set(res.payment_gateways) | set(extracted["payment_gateways"])
        )
        res.ad_pixels = sorted(set(res.ad_pixels) | set(extracted["ad_pixels"]))
        res.cms_stack = sorted(set(res.cms_stack) | set(extracted["cms_stack"]))

        # Smart 1-hop contact page discovery if no TG handle on homepage
        if not res.tg_contacts and res.http_status == 200:
            m_contact = re.search(
                r'href=["\'](/(?:contacts?|kontakty|support|feedback|help|o-nas|about)[a-zA-Z0-9_./-]*)["\']',
                html_body,
                re.IGNORECASE,
            )
            sub_candidates = []
            if m_contact:
                sub_candidates.append(m_contact.group(1))
            elif vertical == "crypto_exchanger":
                sub_candidates.append("/contacts")
            for sub in sub_candidates[:1]:
                try:
                    r_sub = session.get(
                        f"https://{domain}{sub}", timeout=2.5, verify=False
                    )
                    if r_sub.status_code == 200:
                        sub_ext = extract_contacts_and_stack(r_sub.text, domain)
                        res.tg_contacts = sorted(
                            set(res.tg_contacts) | set(sub_ext["tg_contacts"])
                        )[:8]
                        res.vk_contacts = sorted(
                            set(res.vk_contacts) | set(sub_ext.get("vk_contacts", []))
                        )[:4]
                        res.emails = sorted(set(res.emails) | set(sub_ext["emails"]))[
                            :5
                        ]
                        res.phones = sorted(set(res.phones) | set(sub_ext["phones"]))[
                            :5
                        ]
                except Exception:
                    pass

    # Now evaluate fault priority:
    # 1. Hard TLS failure (Expired / Mismatch / Chain Broken / TCP Reset)
    if not cert_info.ok:
        res.healthy = False
        res.fault_code = cert_info.error_code or "TLS_ERROR"
        res.fault_severity = "CRITICAL"
        res.fault_summary = cert_info.error_detail or "Ошибка SSL/TLS"
        res.curl_evidence = (
            f"$ curl -Iv https://{domain}/ (IP {res.ip_address}) -> {res.fault_code}: {res.fault_summary} "
            f"[HTTP fallback status: {res.http_status or 'N/A'}]"
        )
    # 2. HTTP Connection Failure
    elif http_err_str:
        res.healthy = False
        res.fault_code = "HTTP_CONNECTION_DEAD"
        res.fault_severity = "CRITICAL"
        res.fault_summary = f"Веб-сервер не отвечает по HTTPS ({http_err_str})"
        res.curl_evidence = (
            f"$ curl -Iv https://{domain}/ (IP {res.ip_address}) -> {http_err_str}"
        )
    # 3. Cloudflare 520-526 Origin Errors
    elif 520 <= res.http_status <= 526:
        cf_map = {
            520: "Cloudflare 520: Origin-сервер возвращает неизвестную ошибку",
            521: "Cloudflare 521: Web Server Is Down — ваш бэкенд-сервер полностью упал",
            522: "Cloudflare 522: Connection Timed Out — бэкенд не отвечает на запросы Cloudflare (перегрузка или бан IP)",
            523: "Cloudflare 523: Origin Is Unreachable — маршрут до вашего сервера потерян",
            524: "Cloudflare 524: Timeout — скрипт/БД зависает дольше 100 секунд",
            525: "Cloudflare 525: SSL Handshake Failed между Cloudflare и вашим сервером",
            526: "Cloudflare 526: На вашем бэкенде истёк Origin SSL сертификат (Full Strict mode)",
        }
        res.healthy = False
        res.fault_code = f"CLOUDFLARE_{res.http_status}"
        res.fault_severity = "CRITICAL"
        res.fault_summary = cf_map.get(
            res.http_status, f"Ошибка Cloudflare {res.http_status}"
        )
        res.curl_evidence = f"$ curl -Iv https://{domain}/ -> HTTP/{res.http_status} (Origin Down behind Cloudflare, {res.latency_ms}ms)"
    # 4. Standard HTTP 5xx Server Crashes
    elif res.http_status in (500, 502, 503, 504):
        # Ignore pure Cloudflare JS challenge 503 ("Just a moment...")
        if res.http_status == 503 and (
            "Just a moment..." in html_body
            or "cf-browser-verification" in html_body
            or "ddos-guard" in html_body.lower()
        ):
            res.healthy = True
        else:
            status_map = {
                500: "HTTP 500 Internal Server Error — фатальное падение бэкенда на главной странице",
                502: "HTTP 502 Bad Gateway — упал upstream-процесс (PHP-FPM / Node / Python / Gunicorn) за Nginx",
                503: "HTTP 503 Service Unavailable — пул воркеров перегружен или сервер в режиме аварии",
                504: "HTTP 504 Gateway Timeout — бэкенд/БД зависла и не отвечает Nginx вовремя",
            }
            res.healthy = False
            res.fault_code = f"HTTP_{res.http_status}"
            res.fault_severity = "CRITICAL"
            res.fault_summary = status_map[res.http_status]
            res.curl_evidence = f"$ curl -Iv https://{domain}/ (IP {res.ip_address}) -> HTTP {res.http_status} ({res.latency_ms}ms)"
    # 5. Hosting Suspended / Domain Parked Check
    else:
        for code, pattern, desc in SUSPENDED_SIGNATURES:
            if re.search(pattern, html_body, re.IGNORECASE) or (
                "suspendedpage.cgi" in final_url.lower()
            ):
                res.healthy = False
                res.fault_code = code
                res.fault_severity = "CRITICAL"
                res.fault_summary = desc
                res.curl_evidence = f"$ curl -sL https://{domain}/ -> matched '{pattern}' (URL: {final_url})"
                break

        # 6. Soft-500 Fatal Application/DB Crash on HTTP 200
        if res.healthy:
            for code, pattern, desc in SOFT_500_SIGNATURES:
                m = re.search(pattern, html_body, re.IGNORECASE)
                if m:
                    res.healthy = False
                    res.fault_code = code
                    res.fault_severity = "CRITICAL"
                    res.fault_summary = f"{desc} (сервер отдаёт HTTP {res.http_status}, но вместо сайта ошибка: '{m.group(0)[:60]}')"
                    res.curl_evidence = f"$ curl -s https://{domain}/ -> HTTP {res.http_status} body contains: {m.group(0)[:80]}"
                    break

        # 7. SSL Expiring Soon Warning (<= 7 days)
        if res.healthy and cert_info.error_code == "SSL_EXPIRING_SOON":
            res.healthy = False
            res.fault_code = "SSL_EXPIRING_SOON"
            res.fault_severity = "HIGH"
            res.fault_summary = cert_info.error_detail or "Сертификат скоро истекает"
            res.curl_evidence = f"$ openssl s_client -connect {domain}:443 -> notAfter={res.ssl_not_after} ({res.ssl_days_left} days left)"

    if run_osint_fallback and not res.healthy and not res.tg_contacts:
        fb = resolve_fallback_contacts(domain, slug=slug)
        res.tg_contacts = sorted(set(res.tg_contacts) | set(fb["tg_contacts"]))[:8]
        res.emails = sorted(set(res.emails) | set(fb["emails"]))[:5]

    res.ev_score = compute_ev_score(res)
    res.pitch_message = build_pitch_message(res, partners or {})
    return res


class OutageSniperDB:
    """SQLite state machine & pre-outage contact vault."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS targets (
                    domain TEXT PRIMARY KEY,
                    vertical TEXT NOT NULL DEFAULT 'commercial',
                    added_at TEXT NOT NULL,
                    last_checked_at TEXT,
                    last_healthy_at TEXT,
                    consecutive_failures INTEGER NOT NULL DEFAULT 0,
                    state TEXT NOT NULL DEFAULT 'UNKNOWN',
                    fault_code TEXT DEFAULT 'OK',
                    fault_summary TEXT DEFAULT '',
                    http_status INTEGER DEFAULT 0,
                    ssl_days_left REAL,
                    latency_ms INTEGER DEFAULT 0,
                    ip_address TEXT DEFAULT '',
                    tg_contacts TEXT NOT NULL DEFAULT '[]',
                    vk_contacts TEXT NOT NULL DEFAULT '[]',
                    emails TEXT NOT NULL DEFAULT '[]',
                    phones TEXT NOT NULL DEFAULT '[]',
                    payment_gateways TEXT NOT NULL DEFAULT '[]',
                    ad_pixels TEXT NOT NULL DEFAULT '[]',
                    cms_stack TEXT NOT NULL DEFAULT '[]',
                    ev_score INTEGER NOT NULL DEFAULT 0,
                    pitch_message TEXT DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT NOT NULL,
                    vertical TEXT NOT NULL,
                    detected_at TEXT NOT NULL,
                    confirmed_at TEXT NOT NULL,
                    fault_code TEXT NOT NULL,
                    fault_severity TEXT NOT NULL,
                    fault_summary TEXT NOT NULL,
                    http_status INTEGER,
                    ssl_days_left REAL,
                    ip_address TEXT,
                    curl_evidence TEXT,
                    tg_contacts TEXT,
                    vk_contacts TEXT,
                    emails TEXT,
                    phones TEXT,
                    payment_gateways TEXT,
                    ad_pixels TEXT,
                    ev_score INTEGER NOT NULL DEFAULT 0,
                    pitch_message TEXT NOT NULL,
                    UNIQUE(domain, fault_code)
                );
                """
            )
            for tbl in ("targets", "incidents"):
                cols = {
                    r["name"]
                    for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()
                }
                if "vk_contacts" not in cols:
                    conn.execute(
                        f"ALTER TABLE {tbl} ADD COLUMN vk_contacts TEXT NOT NULL DEFAULT '[]'"
                    )

    def upsert_targets(
        self,
        domains_with_vertical: List[Tuple[str, str]],
        pre_contacts: Optional[Dict[str, Dict[str, List[str]]]] = None,
    ) -> int:
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        added = 0
        pre_contacts = pre_contacts or {}
        with self._connect() as conn:
            for raw_dom, vert in domains_with_vertical:
                dom = normalize_domain(raw_dom)
                if not dom or "." not in dom:
                    continue
                meta = pre_contacts.get(dom, {})
                tg_json = json.dumps(meta.get("tg_contacts", []), ensure_ascii=False)
                em_json = json.dumps(meta.get("emails", []), ensure_ascii=False)
                cur = conn.execute(
                    """
                    INSERT INTO targets (domain, vertical, added_at, tg_contacts, emails)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(domain) DO UPDATE SET
                        vertical = excluded.vertical,
                        tg_contacts = CASE
                            WHEN targets.tg_contacts = '[]' AND excluded.tg_contacts != '[]' THEN excluded.tg_contacts
                            ELSE targets.tg_contacts
                        END,
                        emails = CASE
                            WHEN targets.emails = '[]' AND excluded.emails != '[]' THEN excluded.emails
                            ELSE targets.emails
                        END
                    """,
                    (dom, vert, now, tg_json, em_json),
                )
                if cur.rowcount:
                    added += 1
        return added

    def get_cached_meta(self, domain: str) -> dict:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM targets WHERE domain = ?", (domain,)
            ).fetchone()
            if not row:
                return {}
            return {
                "tg_contacts": json.loads(row["tg_contacts"] or "[]"),
                "vk_contacts": json.loads(row["vk_contacts"] or "[]")
                if "vk_contacts" in row.keys()
                else [],
                "emails": json.loads(row["emails"] or "[]"),
                "phones": json.loads(row["phones"] or "[]"),
                "payment_gateways": json.loads(row["payment_gateways"] or "[]"),
                "ad_pixels": json.loads(row["ad_pixels"] or "[]"),
                "cms_stack": json.loads(row["cms_stack"] or "[]"),
                "consecutive_failures": row["consecutive_failures"],
                "state": row["state"],
            }

    def get_all_cached_meta(self) -> Dict[str, dict]:
        """Loads all cached target metadata in a single SQLite read for high-speed batch scanning."""
        out: Dict[str, dict] = {}
        with self._connect() as conn:
            for row in conn.execute("SELECT * FROM targets").fetchall():
                out[row["domain"]] = {
                    "tg_contacts": json.loads(row["tg_contacts"] or "[]"),
                    "vk_contacts": json.loads(row["vk_contacts"] or "[]")
                    if "vk_contacts" in row.keys()
                    else [],
                    "emails": json.loads(row["emails"] or "[]"),
                    "phones": json.loads(row["phones"] or "[]"),
                    "payment_gateways": json.loads(row["payment_gateways"] or "[]"),
                    "ad_pixels": json.loads(row["ad_pixels"] or "[]"),
                    "cms_stack": json.loads(row["cms_stack"] or "[]"),
                    "consecutive_failures": row["consecutive_failures"],
                    "state": row["state"],
                }
        return out

    def record_probes_batch(
        self, results: List[ProbeResult], confirmed: bool = False
    ) -> None:
        """Writes hundreds/thousands of probe results in a single ACID transaction."""
        if not results:
            return
        with self._connect() as conn:
            existing_rows = {
                r["domain"]: r
                for r in conn.execute(
                    "SELECT domain, consecutive_failures, last_healthy_at, tg_contacts, vk_contacts, emails, phones, payment_gateways, ad_pixels, cms_stack FROM targets"
                ).fetchall()
            }
            for res in results:
                row = existing_rows.get(res.domain)
                prev_failures = row["consecutive_failures"] if row else 0
                last_healthy = row["last_healthy_at"] if row else None
                if row:
                    res.tg_contacts = sorted(
                        set(json.loads(row["tg_contacts"] or "[]"))
                        | set(res.tg_contacts)
                    )[:8]
                    res.vk_contacts = sorted(
                        set(json.loads(row["vk_contacts"] or "[]"))
                        | set(res.vk_contacts)
                    )[:4]
                    res.emails = sorted(
                        set(json.loads(row["emails"] or "[]")) | set(res.emails)
                    )[:5]
                    res.phones = sorted(
                        set(json.loads(row["phones"] or "[]")) | set(res.phones)
                    )[:5]
                    res.payment_gateways = sorted(
                        set(json.loads(row["payment_gateways"] or "[]"))
                        | set(res.payment_gateways)
                    )
                    res.ad_pixels = sorted(
                        set(json.loads(row["ad_pixels"] or "[]")) | set(res.ad_pixels)
                    )
                    res.cms_stack = sorted(
                        set(json.loads(row["cms_stack"] or "[]")) | set(res.cms_stack)
                    )

                if res.healthy:
                    new_failures = 0
                    new_state = "HEALTHY"
                    last_healthy = res.checked_at
                else:
                    new_failures = prev_failures + 1
                    new_state = (
                        "CONFIRMED_OUTAGE"
                        if (confirmed or new_failures >= 2)
                        else "SUSPECT"
                    )

                conn.execute(
                    """
                    INSERT INTO targets (
                        domain, vertical, added_at, last_checked_at, last_healthy_at,
                        consecutive_failures, state, fault_code, fault_summary,
                        http_status, ssl_days_left, latency_ms, ip_address,
                        tg_contacts, vk_contacts, emails, phones, payment_gateways, ad_pixels, cms_stack,
                        ev_score, pitch_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(domain) DO UPDATE SET
                        last_checked_at = excluded.last_checked_at,
                        last_healthy_at = excluded.last_healthy_at,
                        consecutive_failures = excluded.consecutive_failures,
                        state = excluded.state,
                        fault_code = excluded.fault_code,
                        fault_summary = excluded.fault_summary,
                        http_status = excluded.http_status,
                        ssl_days_left = excluded.ssl_days_left,
                        latency_ms = excluded.latency_ms,
                        ip_address = excluded.ip_address,
                        tg_contacts = excluded.tg_contacts,
                        vk_contacts = excluded.vk_contacts,
                        emails = excluded.emails,
                        phones = excluded.phones,
                        payment_gateways = excluded.payment_gateways,
                        ad_pixels = excluded.ad_pixels,
                        cms_stack = excluded.cms_stack,
                        ev_score = excluded.ev_score,
                        pitch_message = excluded.pitch_message
                    """,
                    (
                        res.domain,
                        res.vertical,
                        res.checked_at,
                        res.checked_at,
                        last_healthy,
                        new_failures,
                        new_state,
                        res.fault_code,
                        res.fault_summary,
                        res.http_status,
                        res.ssl_days_left,
                        res.latency_ms,
                        res.ip_address,
                        json.dumps(res.tg_contacts, ensure_ascii=False),
                        json.dumps(res.vk_contacts, ensure_ascii=False),
                        json.dumps(res.emails, ensure_ascii=False),
                        json.dumps(res.phones, ensure_ascii=False),
                        json.dumps(res.payment_gateways, ensure_ascii=False),
                        json.dumps(res.ad_pixels, ensure_ascii=False),
                        json.dumps(res.cms_stack, ensure_ascii=False),
                        res.ev_score,
                        res.pitch_message,
                    ),
                )
                if res.healthy:
                    conn.execute(
                        "DELETE FROM incidents WHERE domain = ?", (res.domain,)
                    )
                elif new_state == "CONFIRMED_OUTAGE":
                    conn.execute(
                        """
                        INSERT INTO incidents (
                            domain, vertical, detected_at, confirmed_at,
                            fault_code, fault_severity, fault_summary,
                            http_status, ssl_days_left, ip_address, curl_evidence,
                            tg_contacts, vk_contacts, emails, phones, payment_gateways, ad_pixels,
                            ev_score, pitch_message
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(domain, fault_code) DO UPDATE SET
                            confirmed_at = excluded.confirmed_at,
                            fault_summary = excluded.fault_summary,
                            http_status = excluded.http_status,
                            ssl_days_left = excluded.ssl_days_left,
                            curl_evidence = excluded.curl_evidence,
                            tg_contacts = excluded.tg_contacts,
                            vk_contacts = excluded.vk_contacts,
                            emails = excluded.emails,
                            phones = excluded.phones,
                            ev_score = excluded.ev_score,
                            pitch_message = excluded.pitch_message
                        """,
                        (
                            res.domain,
                            res.vertical,
                            res.checked_at,
                            res.checked_at,
                            res.fault_code,
                            res.fault_severity,
                            res.fault_summary,
                            res.http_status,
                            res.ssl_days_left,
                            res.ip_address,
                            res.curl_evidence,
                            json.dumps(res.tg_contacts, ensure_ascii=False),
                            json.dumps(res.vk_contacts, ensure_ascii=False),
                            json.dumps(res.emails, ensure_ascii=False),
                            json.dumps(res.phones, ensure_ascii=False),
                            json.dumps(res.payment_gateways, ensure_ascii=False),
                            json.dumps(res.ad_pixels, ensure_ascii=False),
                            res.ev_score,
                            res.pitch_message,
                        ),
                    )

    def record_probe(self, res: ProbeResult, confirmed: bool = False) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT consecutive_failures, last_healthy_at, tg_contacts, emails, phones, payment_gateways, ad_pixels, cms_stack FROM targets WHERE domain = ?",
                (res.domain,),
            ).fetchone()

            prev_failures = row["consecutive_failures"] if row else 0
            last_healthy = row["last_healthy_at"] if row else None

            # Merge contacts with existing vault so we NEVER lose pre-cached contacts when a site goes down
            if row:
                res.tg_contacts = sorted(
                    set(json.loads(row["tg_contacts"] or "[]")) | set(res.tg_contacts)
                )[:8]
                res.emails = sorted(
                    set(json.loads(row["emails"] or "[]")) | set(res.emails)
                )[:5]
                res.phones = sorted(
                    set(json.loads(row["phones"] or "[]")) | set(res.phones)
                )[:5]
                res.payment_gateways = sorted(
                    set(json.loads(row["payment_gateways"] or "[]"))
                    | set(res.payment_gateways)
                )
                res.ad_pixels = sorted(
                    set(json.loads(row["ad_pixels"] or "[]")) | set(res.ad_pixels)
                )
                res.cms_stack = sorted(
                    set(json.loads(row["cms_stack"] or "[]")) | set(res.cms_stack)
                )

            if res.healthy:
                new_failures = 0
                new_state = "HEALTHY"
                last_healthy = res.checked_at
            else:
                new_failures = prev_failures + 1
                new_state = (
                    "CONFIRMED_OUTAGE"
                    if (confirmed or new_failures >= 2)
                    else "SUSPECT"
                )

            conn.execute(
                """
                INSERT INTO targets (
                    domain, vertical, added_at, last_checked_at, last_healthy_at,
                    consecutive_failures, state, fault_code, fault_summary,
                    http_status, ssl_days_left, latency_ms, ip_address,
                    tg_contacts, emails, phones, payment_gateways, ad_pixels, cms_stack,
                    ev_score, pitch_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(domain) DO UPDATE SET
                    last_checked_at = excluded.last_checked_at,
                    last_healthy_at = excluded.last_healthy_at,
                    consecutive_failures = excluded.consecutive_failures,
                    state = excluded.state,
                    fault_code = excluded.fault_code,
                    fault_summary = excluded.fault_summary,
                    http_status = excluded.http_status,
                    ssl_days_left = excluded.ssl_days_left,
                    latency_ms = excluded.latency_ms,
                    ip_address = excluded.ip_address,
                    tg_contacts = excluded.tg_contacts,
                    emails = excluded.emails,
                    phones = excluded.phones,
                    payment_gateways = excluded.payment_gateways,
                    ad_pixels = excluded.ad_pixels,
                    cms_stack = excluded.cms_stack,
                    ev_score = excluded.ev_score,
                    pitch_message = excluded.pitch_message
                """,
                (
                    res.domain,
                    res.vertical,
                    res.checked_at,
                    res.checked_at,
                    last_healthy,
                    new_failures,
                    new_state,
                    res.fault_code,
                    res.fault_summary,
                    res.http_status,
                    res.ssl_days_left,
                    res.latency_ms,
                    res.ip_address,
                    json.dumps(res.tg_contacts, ensure_ascii=False),
                    json.dumps(res.emails, ensure_ascii=False),
                    json.dumps(res.phones, ensure_ascii=False),
                    json.dumps(res.payment_gateways, ensure_ascii=False),
                    json.dumps(res.ad_pixels, ensure_ascii=False),
                    json.dumps(res.cms_stack, ensure_ascii=False),
                    res.ev_score,
                    res.pitch_message,
                ),
            )

            if res.healthy:
                conn.execute("DELETE FROM incidents WHERE domain = ?", (res.domain,))
            elif new_state == "CONFIRMED_OUTAGE":
                conn.execute(
                    """
                    INSERT INTO incidents (
                        domain, vertical, detected_at, confirmed_at,
                        fault_code, fault_severity, fault_summary,
                        http_status, ssl_days_left, ip_address, curl_evidence,
                        tg_contacts, emails, phones, payment_gateways, ad_pixels,
                        ev_score, pitch_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(domain, fault_code) DO UPDATE SET
                        confirmed_at = excluded.confirmed_at,
                        fault_summary = excluded.fault_summary,
                        http_status = excluded.http_status,
                        ssl_days_left = excluded.ssl_days_left,
                        curl_evidence = excluded.curl_evidence,
                        tg_contacts = excluded.tg_contacts,
                        emails = excluded.emails,
                        phones = excluded.phones,
                        ev_score = excluded.ev_score,
                        pitch_message = excluded.pitch_message
                    """,
                    (
                        res.domain,
                        res.vertical,
                        res.checked_at,
                        res.checked_at,
                        res.fault_code,
                        res.fault_severity,
                        res.fault_summary,
                        res.http_status,
                        res.ssl_days_left,
                        res.ip_address,
                        res.curl_evidence,
                        json.dumps(res.tg_contacts, ensure_ascii=False),
                        json.dumps(res.emails, ensure_ascii=False),
                        json.dumps(res.phones, ensure_ascii=False),
                        json.dumps(res.payment_gateways, ensure_ascii=False),
                        json.dumps(res.ad_pixels, ensure_ascii=False),
                        res.ev_score,
                        res.pitch_message,
                    ),
                )


def load_partners(path: Path = PARTNERS_PATH) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def verify_multi_geo_checkhost(res: ProbeResult, partners: dict) -> ProbeResult:
    """
    Verifies a suspect outage across Russian (ru1, ru2) and European (de4, nl1) nodes
    via check-host.net JSON API.
    - Eliminates false positives when DDoS-Guard/Qrator blocks only our scanner's VPS subnet.
    - Detects split-horizon RKN / Russian ISP blocks (EU=200 OK, RU=Timeout/Reset).
    - Attaches permanent independent proof link (https://check-host.net/check-report/<id>).
    """
    nodes = [
        "ru1.node.check-host.net",
        "ru2.node.check-host.net",
        "de4.node.check-host.net",
        "nl1.node.check-host.net",
    ]
    node_query = "&".join(f"node={n}" for n in nodes)
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    try:
        init_r = requests.get(
            f"https://check-host.net/check-http?host=https://{res.domain}&{node_query}",
            headers=headers,
            timeout=7.0,
        )
        if init_r.status_code != 200:
            return res
        init_data = init_r.json()
        req_id = init_data.get("request_id")
        if not req_id:
            return res

        poll_data = {}
        for wait_s in (2.6, 2.0):
            time.sleep(wait_s)
            pr = requests.get(
                f"https://check-host.net/check-result/{req_id}",
                headers=headers,
                timeout=7.0,
            )
            if pr.status_code == 200:
                poll_data = pr.json() or {}
                if sum(1 for v in poll_data.values() if v is not None) >= 2:
                    break

        ru_statuses = []
        eu_statuses = []
        observed_5xx = []
        for n_key, val in poll_data.items():
            if not val or not isinstance(val, list) or not val[0]:
                continue
            entry = val[0]
            # entry format: [ok_flag (1 or 0), latency_float, status_text, http_code_str, ip_str]
            ok_flag = entry[0]
            http_code = str(entry[3]) if len(entry) > 3 and entry[3] is not None else ""
            status_txt = (
                str(entry[2]) if len(entry) > 2 and entry[2] is not None else ""
            )
            is_up = (
                (ok_flag == 1)
                or (http_code in ("200", "301", "302", "307", "308", "401", "403"))
                or ("OK" in status_txt)
            )
            if http_code in (
                "500",
                "502",
                "503",
                "504",
                "520",
                "521",
                "522",
                "523",
                "524",
                "525",
                "526",
            ):
                observed_5xx.append((http_code, status_txt))
            if n_key.startswith("ru"):
                ru_statuses.append((is_up, http_code, status_txt))
            else:
                eu_statuses.append((is_up, http_code, status_txt))

        ru_any_up = any(x[0] for x in ru_statuses)
        eu_any_up = any(x[0] for x in eu_statuses)
        report_url = f"https://check-host.net/check-report/{req_id}"

        # Case 1: False positive from local subnet firewall (DDoS-Guard / StormWall / Cloudflare WAF)
        if res.fault_code in (
            "TCP_443_TIMEOUT",
            "HTTP_CONNECTION_DEAD",
            "TLS_HANDSHAKE_RESET",
        ) and (ru_any_up and eu_any_up):
            res.healthy = True
            res.fault_code = "OK"
            res.fault_severity = "NONE"
            res.fault_summary = (
                "Работает штатно (доступен из РФ и Европы, фильтрация подсети ДЦ)"
            )
            res.ev_score = 0
            res.pitch_message = ""
            return res

        # Case 2: Alive in RU or EU when only 1 region responded and showed 200/403 on timeout fault
        if res.fault_code in ("TCP_443_TIMEOUT", "HTTP_CONNECTION_DEAD") and (
            (ru_any_up and not eu_statuses) or (eu_any_up and not ru_statuses)
        ):
            res.healthy = True
            res.fault_code = "OK"
            res.fault_severity = "NONE"
            res.fault_summary = "Работает штатно"
            res.ev_score = 0
            res.pitch_message = ""
            return res

        # Case 2b: Check-host revealed a concrete HTTP 5xx (e.g., 502/503) across nodes when our IP timed out
        if observed_5xx and res.fault_code in (
            "TCP_443_TIMEOUT",
            "HTTP_CONNECTION_DEAD",
        ):
            code_5xx, txt_5xx = observed_5xx[0]
            res.http_status = int(code_5xx)
            res.fault_code = f"HTTP_{code_5xx}_GLOBAL"
            res.fault_severity = "CRITICAL"
            res.fault_summary = (
                f"HTTP {code_5xx} ({txt_5xx}) во всех точках проверки РФ и Европы — "
                f"сервер/бэкенд в состоянии аварии"
            )

        # Case 3: Split-horizon block — works in EU (200 OK), dead in RU!
        if (
            eu_any_up
            and ru_statuses
            and not ru_any_up
            and res.fault_code
            in ("TCP_443_TIMEOUT", "HTTP_CONNECTION_DEAD", "TLS_HANDSHAKE_RESET")
        ):
            ru_err = ru_statuses[0][2]
            res.fault_code = "RKN_RU_ISP_BLOCK"
            res.fault_severity = "CRITICAL"
            res.fault_summary = (
                f"Сайт открывается из Европы (200 OK), но недоступен из сетей РФ ({ru_err}) — "
                f"блокировка ТСПУ/РКН или фильтрация российских маршрутов"
            )

        if report_url not in res.curl_evidence:
            res.curl_evidence = (
                f"{res.curl_evidence} | Независимый гео-чек (РФ+ЕС): {report_url}"
            )
        res.ev_score = compute_ev_score(res)
        res.pitch_message = build_pitch_message(res, partners)
    except Exception:
        pass
    return res


DETERMINISTIC_FAULT_CODES = {
    "SSL_EXPIRED",
    "SSL_EXPIRING_SOON",
    "SSL_HOSTNAME_MISMATCH",
    "SSL_CHAIN_BROKEN",
    "CLOUDFLARE_520",
    "CLOUDFLARE_521",
    "CLOUDFLARE_522",
    "CLOUDFLARE_523",
    "CLOUDFLARE_524",
    "CLOUDFLARE_525",
    "CLOUDFLARE_526",
    "HTTP_500",
    "HTTP_502",
    "HTTP_503",
    "HTTP_504",
    "HOSTING_SUSPENDED",
    "DOMAIN_EXPIRED_PARKED",
    "DB_CONNECTION_CRASH",
    "BITRIX_DB_CRASH",
    "MYSQL_FATAL_CRASH",
    "POSTGRES_FATAL_CRASH",
    "REDIS_CRASH",
    "PHP_FATAL_CRASH",
    "NEXTJS_RUNTIME_CRASH",
    "LARAVEL_SYMFONY_CRASH",
}


def run_double_tap_scan(
    db: OutageSniperDB,
    targets: List[Tuple[str, str]],
    workers: int = 75,
    double_tap_delay: float = 1.0,
    slug_map: Optional[Dict[str, str]] = None,
    max_checkhost_verifications: int = 28,
) -> List[ProbeResult]:
    """
    Scans thousands of commercial targets concurrently with ThreadPoolExecutor.
    - Stage 1: High-concurrency 7-Layer probe across all targets (with single-read SQLite cache).
    - Stage 2: Double-Tap re-verification + Multi-Geo check-host.net validation (RU + EU nodes)
      to eliminate DDoS-Guard/Qrator/Geo-IP false positives while confirming real HTTP 5xx,
      Cloudflare 52x, SSL expired/expiring, and DB/application crashes.
    """
    partners = load_partners()
    slug_map = slug_map or {}
    all_cached_meta = db.get_all_cached_meta()
    confirmed_outages: List[ProbeResult] = []
    healthy_batch: List[ProbeResult] = []
    suspects: List[Tuple[str, str, ProbeResult]] = []

    def _worker(item: Tuple[str, str]) -> Tuple[str, str, ProbeResult]:
        dom, vert = item
        dom = normalize_domain(dom)
        meta = all_cached_meta.get(dom, {})
        res = probe_domain(
            dom,
            vert,
            cached_meta=meta,
            partners=partners,
            timeout=4.5,
            slug=slug_map.get(dom, ""),
            run_osint_fallback=False,
        )
        return (dom, vert, res)

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for dom, vert, res in pool.map(_worker, targets):
            if res.healthy:
                healthy_batch.append(res)
            else:
                suspects.append((dom, vert, res))

    # Batch-write all healthy results in 1 transaction
    db.record_probes_batch(healthy_batch, confirmed=False)

    if suspects:
        if double_tap_delay > 0:
            time.sleep(double_tap_delay)

        # Prioritize suspects for Multi-Geo check-host.net verification:
        # 1. Targets with cached/extracted Telegram contacts or catalog slug
        # 2. Deterministic server/SSL faults
        def _suspect_priority(
            item: Tuple[str, str, ProbeResult],
        ) -> Tuple[int, int, str]:
            dom, vert, r = item
            has_tg = 1 if r.tg_contacts else 0
            in_catalog = 1 if dom in slug_map else 0
            is_det = 1 if r.fault_code in DETERMINISTIC_FAULT_CODES else 0
            return (-(has_tg * 4 + in_catalog * 2 + is_det), -r.ev_score, dom)

        suspects.sort(key=_suspect_priority)

        # Filter out low-value uncataloged DNS_NXDOMAIN or parked shared-hosting SSL mismatches without contacts
        filtered_suspects: List[Tuple[str, str, ProbeResult, bool]] = []
        reverified_results: List[ProbeResult] = []
        checkhost_used = 0
        for dom, vert, r in suspects:
            is_det = r.fault_code in DETERMINISTIC_FAULT_CODES
            has_real_contact = bool(
                r.tg_contacts
                or r.phones
                or [e for e in r.emails if not e.startswith("support@")]
            )
            has_tg_or_cat = bool(r.tg_contacts or dom in slug_map)

            if r.fault_code == "DNS_NXDOMAIN_OR_SERVFAIL":
                # Keep DNS failures only for cataloged exchangers or targets with cached contacts
                if has_tg_or_cat:
                    filtered_suspects.append((dom, vert, r, False))
                continue

            if r.fault_code in (
                "SSL_HOSTNAME_MISMATCH",
                "SSL_CHAIN_BROKEN",
                "DOMAIN_EXPIRED_PARKED",
                "HOSTING_SUSPENDED",
            ) and not (has_tg_or_cat or has_real_contact):
                # Skip unconfigured/abandoned shared-hosting domains that have zero contacts
                continue

            if is_det:
                # Deterministic HTTP 5xx / Cloudflare 52x / SSL / Soft-500 crash
                use_ch = bool(
                    (r.tg_contacts or dom in slug_map)
                    and r.fault_code != "SSL_EXPIRING_SOON"
                    and checkhost_used < max_checkhost_verifications
                )
                if use_ch:
                    checkhost_used += 1
                filtered_suspects.append((dom, vert, r, use_ch))
            else:
                # Network-level timeout / reset / connection error:
                # MUST be verified via check-host.net Multi-Geo to prevent DDoS-Guard / Geo-IP false positives!
                if has_tg_or_cat and checkhost_used < max_checkhost_verifications:
                    checkhost_used += 1
                    filtered_suspects.append((dom, vert, r, True))
                else:
                    # Mark unverified timeout as subnet-filtered healthy so zero false positives leak
                    r.healthy = True
                    r.fault_code = "OK"
                    r.fault_severity = "NONE"
                    r.fault_summary = (
                        "Фильтрация зарубежной подсети (пропущено без Multi-Geo)"
                    )
                    r.ev_score = 0
                    r.pitch_message = ""
                    reverified_results.append(r)

        def _reverify(item: Tuple[str, str, ProbeResult, bool]) -> ProbeResult:
            dom, vert, first_res, run_checkhost = item
            meta = dict(all_cached_meta.get(dom, {}))
            meta["tg_contacts"] = sorted(
                set(meta.get("tg_contacts", [])) | set(first_res.tg_contacts)
            )
            meta["emails"] = sorted(set(meta.get("emails", [])) | set(first_res.emails))
            meta["phones"] = sorted(set(meta.get("phones", [])) | set(first_res.phones))
            second_res = probe_domain(
                dom,
                vert,
                cached_meta=meta,
                partners=partners,
                timeout=5.5,
                slug=slug_map.get(dom, ""),
                run_osint_fallback=False,
            )
            if not second_res.healthy and run_checkhost:
                second_res = verify_multi_geo_checkhost(second_res, partners)
            if not second_res.healthy and not second_res.tg_contacts:
                # Run active OSINT contact resolver for confirmed outages
                fb = resolve_fallback_contacts(
                    dom, slug=slug_map.get(dom, ""), timeout=2.5
                )
                second_res.tg_contacts = sorted(
                    set(second_res.tg_contacts) | set(fb["tg_contacts"])
                )[:8]
                second_res.emails = sorted(set(second_res.emails) | set(fb["emails"]))[
                    :5
                ]
                second_res.ev_score = compute_ev_score(second_res)
                second_res.pitch_message = build_pitch_message(second_res, partners)
            return second_res

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(10, max(1, len(filtered_suspects)))
        ) as pool2:
            for rev_res in pool2.map(_reverify, filtered_suspects):
                # If DNS is completely dead (NXDOMAIN), support@<domain> cannot receive mail — require a Telegram handle
                if (
                    not rev_res.healthy
                    and rev_res.fault_code == "DNS_NXDOMAIN_OR_SERVFAIL"
                    and not rev_res.tg_contacts
                ):
                    rev_res.healthy = True
                    rev_res.fault_code = "OK"
                    rev_res.fault_severity = "NONE"
                    rev_res.fault_summary = (
                        "Домен снят с делегирования (без активного TG)"
                    )
                    rev_res.ev_score = 0
                    rev_res.pitch_message = ""
                reverified_results.append(rev_res)
                if not rev_res.healthy:
                    confirmed_outages.append(rev_res)

        # Persist all reverified results in batch
        db.record_probes_batch(reverified_results, confirmed=True)

    confirmed_outages.sort(key=lambda x: (-x.ev_score, x.domain))
    return confirmed_outages
