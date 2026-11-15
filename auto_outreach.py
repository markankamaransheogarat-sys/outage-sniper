#!/usr/bin/env python3
"""
auto_outreach.py: Autonomous AI-Verified Multi-Channel Contact Resolver & Outreach Dispatcher.

Pipeline (Zero manual copy-paste):
  1. Deep Contact Discovery (Telegram + VK + Email):
     - Probes candidate Telegram handles (@<stem>_support, @<stem>_manager, @<stem>_bot, etc.)
       and extracted handles against https://t.me/<handle>.
     - Extracts VK community/admin links (https://vk.com/<slug>) from site HTML when available.
  2. Gemini 3.1 Flash Lite (`gemini-3.1-flash-lite-preview`) AI Verification & Pitching:
     - Filters out coincidental/unrelated Telegram accounts (e.g., matching unrelated brands)
       and ranks the real support/owner handle #1.
     - Crafts a concise, natural, human-sounding B2B outage message tailored to the exact
       domain, vertical, fault code, and independent check-host.net proof link.
  3. Multi-Channel Automated Delivery:
     - Telegram MTProto (via Telethon): sends directly to verified `SUPPORT_BOT` and `DM_USER`
       accounts with anti-flood pacing & `outreach_log` deduplication.
     - VK API (`VK_ACCESS_TOKEN` in .env): sends directly via `messages.send` to `vk.com/<slug>`.
     - SMTP Email (`SMTP_HOST/USER/PASS` in .env): sends diagnostic email to real verified emails.
  4. Owner Telegram Summary Notification via Bot API.
"""

from __future__ import annotations

import argparse
import asyncio
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import smtplib
import sqlite3
import subprocess
import time
from email.message import EmailMessage
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests

from outage_sniper import (
    BASE_DIR,
    DEFAULT_DB_PATH,
    USER_AGENT,
    OutageSniperDB,
    ProbeResult,
    build_pitch_message,
    compute_ev_score,
    load_partners,
)

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
LOCAL_ENV_PATH = BASE_DIR / ".env"
DEADHEAD_ENV_PATH = Path(
    "/root/.gemini/antigravity-cli/scratch/deadhead-dispatcher/.env"
)

BLACKLISTED_HANDLES = {
    "altynremont",
    "altynstore",
    "altyn_bot",
    "xchangebot",
    "mycryptobot",
    "easyglobalbot",
    "notifications",
    "shuffle",
    "casino_volk",
    "cold",
    "media",
    "network",
    "sska_bot",
    "obtc_bot",
}

BLACKLISTED_TITLES = (
    "museumbot",
    "cryptobot",
    "altyn.ai",
    "экосистема благодарностей",
    "алтын ремонт",
    "altyn store",
    "skuknubot",
    "tc_bot",
    "media @notifications",
)


def load_env_config() -> Dict[str, str]:
    """Loads configuration from local .env, falling back to environment variables and deadhead .env."""
    cfg: Dict[str, str] = {}
    for env_path in (DEADHEAD_ENV_PATH, LOCAL_ENV_PATH):
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    for k, v in os.environ.items():
        if v:
            cfg[k] = v
    return cfg


def init_outreach_table(db_path: Path = DEFAULT_DB_PATH) -> None:
    with sqlite3.connect(str(db_path), timeout=30.0) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS outreach_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT NOT NULL,
                fault_code TEXT NOT NULL,
                target_handle TEXT NOT NULL,
                handle_type TEXT NOT NULL,
                handle_title TEXT DEFAULT '',
                status TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                error_detail TEXT DEFAULT '',
                UNIQUE(domain, target_handle)
            );
            """
        )


def call_gemini(
    prompt: str,
    cfg: Dict[str, str],
    temperature: float = 0.2,
    json_mode: bool = False,
    timeout: float = 20.0,
) -> Optional[str]:
    """Calls Gemini 3.1 Flash Lite (`gemini-3.1-flash-lite-preview`) via REST API."""
    api_key = cfg.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    model = cfg.get("GEMINI_MODEL", "gemini-3.1-flash-lite-preview").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    gen_cfg: Dict[str, object] = {
        "temperature": temperature,
        "maxOutputTokens": 2048,
    }
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"
    for attempt in range(2):
        try:
            r = requests.post(
                url,
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": gen_cfg,
                },
                timeout=timeout,
            )
            if r.status_code in (429, 503) and attempt == 0:
                time.sleep(2.0)
                continue
            if r.status_code != 200:
                return None
            data = r.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            if attempt == 0:
                time.sleep(1.0)
    return None


def classify_telegram_handle(
    handle: str, domain: str, timeout: float = 4.5
) -> Optional[Dict[str, str]]:
    """Probes https://t.me/<handle> and returns live DM_USER or SUPPORT_BOT metadata."""
    clean_h = handle.strip().lstrip("@")
    if not clean_h or len(clean_h) < 4 or clean_h.lower() in BLACKLISTED_HANDLES:
        return None

    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(f"https://t.me/{clean_h}", headers=headers, timeout=timeout)
        if resp.status_code != 200 or 'class="tgme_page_title"' not in resp.text:
            return None

        tit_m = re.search(
            r'<div class="tgme_page_title"><span[^>]*>([^<]+)</span>', resp.text
        )
        act_m = re.search(
            r'<a class="tgme_action_button_new[^"]*"[^>]*>([^<]+)</a>', resp.text
        )
        desc_m = re.search(
            r'<div class="tgme_page_description[^>]*>(.*?)</div>', resp.text, re.S
        )

        title = html.unescape(tit_m.group(1).strip()) if tit_m else ""
        action = act_m.group(1).strip() if act_m else ""
        bio = (
            html.unescape(re.sub(r"<[^>]+>", " ", desc_m.group(1)).strip())
            if desc_m
            else ""
        )

        if not title or action not in ("Send Message", "Start Bot"):
            return None

        combined_lower = f"{title} {bio}".lower()
        if any(bad in combined_lower for bad in BLACKLISTED_TITLES):
            return None

        stem = domain.split(".")[0].replace("-", "").lower()
        dom_u = domain.replace(".", "_").replace("-", "_").lower()

        relevance_ok = (
            domain.lower() in combined_lower
            or dom_u in clean_h.lower()
            or stem in clean_h.lower()
            or stem in combined_lower
        )
        if not relevance_ok:
            return None

        kind = "DM_USER" if action == "Send Message" else "SUPPORT_BOT"
        return {
            "handle": f"@{clean_h}",
            "kind": kind,
            "title": title,
            "bio": bio[:160],
        }
    except Exception:
        return None


def verify_contacts_batch_with_gemini(
    batch_payload: List[Dict],
    cfg: Dict[str, str],
) -> Dict[str, List[str]]:
    """
    Uses chunked Gemini 3.1 Flash Lite batch calls to filter out unrelated/coincidental
    Telegram handles across outage domains.
    Returns mapping: domain -> ordered list of valid lowercase @handles.
    """
    if not batch_payload or not cfg.get("GEMINI_API_KEY"):
        return {}

    merged: Dict[str, List[str]] = {}
    chunk_size = 8
    for i in range(0, len(batch_payload), chunk_size):
        chunk = batch_payload[i : i + chunk_size]
        prompt = (
            "You are verifying whether candidate Telegram handles genuinely belong to each commercial website.\n"
            "For each domain, KEEP only handles whose title/bio/username clearly belong to that website's official support, "
            "manager, or official bot. REJECT unrelated people (e.g. Robby Chirchir for hobit.cc, Feruzbek Aliev for uranus.ru), "
            "unrelated brands (e.g. MEXC exchange or MEX STORE for mex.exchange, MLM Business Club for guide.spainnordtur.com, "
            "Social Provider for media.weekend.tilda.ws, matterbot for ru.inmovirto.com, perceater for xenex.site, "
            "unrelated crypto bots or generic unrelated names).\n\n"
            f"Input JSON:\n{json.dumps(chunk, ensure_ascii=False)}\n\n"
            "Return ONLY a JSON object mapping each domain string to an array of valid handles ordered with human support/manager first and official bot second, e.g.:\n"
            '{"hobit.cc": ["@hobit_bot"], "mex.exchange": []}'
        )
        raw = call_gemini(prompt, cfg, temperature=0.0, json_mode=True, timeout=25.0)
        if not raw:
            continue
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                for k, v in parsed.items():
                    if isinstance(v, list):
                        merged[k] = [str(h).lower() for h in v]
        except Exception:
            continue
    return merged


def craft_pitch_with_gemini(
    res: ProbeResult,
    target_contact: str,
    channel: str,
    partners: dict,
    cfg: Dict[str, str],
) -> str:
    """
    Uses Gemini 3.1 Flash Lite to craft a crisp, human, non-spammy outage message
    tailored to the exact domain, error, independent check-host link, and channel (Telegram / VK / Email).
    """
    if not cfg.get("GEMINI_API_KEY"):
        return build_pitch_message(res, partners)

    proxy_line = partners.get("proxy_network", {}).get("pitch_line", "")
    pay_line = partners.get("payment_backup", {}).get("pitch_line", "")
    prompt = (
        "Напиши короткое, живое, профессиональное сообщение в личку владельцу/админу сайта от лица системного инженера.\n"
        "Тон: деловой, без воды и инфоцыганства, как опытный DevOps пишет коллеге.\n"
        f"Канал отправки: {channel} (получатель: {target_contact})\n"
        f"Сайт: https://{res.domain} (ниша: {res.vertical})\n"
        f"Код ошибки: {res.fault_code}\n"
        f"Диагноз: {res.fault_summary}\n"
        f"Технический дамп: {res.curl_evidence}\n"
        f"Подключённые платёжки/метрики: {', '.join(res.payment_gateways + res.ad_pixels) or 'не определены'}\n\n"
        "Требования:\n"
        "1. 1-2 фразы: что именно сейчас сломалось на их сайте (укажи домен и точную ошибку/код).\n"
        "2. Обязательно приложи технический дамп (и ссылку на check-host.net, если она есть в дампе).\n"
        "3. Предложи починить под ключ за 15–20 минут (оплата строго по факту восстановления).\n"
        f"4. В конце коротко добавь 2 резервных инструмента на случай блокировки/неоплаты:\n"
        f"   - {proxy_line}\n"
        f"   - {pay_line}\n"
        "Не используй markdown-заголовки #, только чистый текст (до 900 символов)."
    )
    ai_text = call_gemini(prompt, cfg, temperature=0.35, json_mode=False)
    if ai_text and res.domain in ai_text and len(ai_text.strip()) > 80:
        return ai_text.strip()
    return build_pitch_message(res, partners)


def discover_verified_contacts_for_outages(
    db_path: Path = DEFAULT_DB_PATH,
    workers: int = 6,
    cfg: Optional[Dict[str, str]] = None,
) -> List[Dict]:
    """
    Scans all confirmed outages in `incidents`, discovers & AI-verifies real
    Telegram (`DM_USER`/`SUPPORT_BOT`), VK (`vk_contacts`), and Email contacts.
    """
    cfg = cfg or load_env_config()
    init_outreach_table(db_path)
    partners = load_partners()

    with sqlite3.connect(str(db_path), timeout=30.0) as conn:
        conn.row_factory = sqlite3.Row
        incidents = conn.execute(
            "SELECT * FROM incidents ORDER BY ev_score DESC, domain ASC"
        ).fetchall()
        already_sent = {
            (r["domain"], r["target_handle"].lower())
            for r in conn.execute(
                "SELECT domain, target_handle FROM outreach_log WHERE status = 'SENT'"
            ).fetchall()
        }

    def _process_incident(row: sqlite3.Row) -> Optional[Dict]:
        dom = row["domain"]
        fc = row["fault_code"]
        existing_tgs = json.loads(row["tg_contacts"] or "[]")
        vk_links = (
            json.loads(row["vk_contacts"] or "[]")
            if "vk_contacts" in row.keys()
            else []
        )
        emails = json.loads(row["emails"] or "[]")
        phones = json.loads(row["phones"] or "[]")

        stem = dom.split(".")[0].replace("-", "")
        dom_u = dom.replace(".", "_").replace("-", "_")

        candidates: List[str] = []
        for h in existing_tgs:
            ch = h.strip().lstrip("@")
            if ch and ch not in candidates:
                candidates.append(ch)
        for gen in (
            f"{stem}_support",
            f"{stem}support",
            f"{stem}_manager",
            f"{stem}_operator",
            f"{stem}_bot",
            f"{stem}bot",
            dom_u,
            stem,
        ):
            if len(gen) >= 4 and gen not in candidates:
                candidates.append(gen)

        raw_verified: List[Dict[str, str]] = []
        seen_lower = set()
        for cand in candidates[:9]:
            info = classify_telegram_handle(cand, dom)
            if info and info["handle"].lower() not in seen_lower:
                seen_lower.add(info["handle"].lower())
                raw_verified.append(info)

        # Real non-dummy emails
        real_emails = [
            e
            for e in emails
            if not (fc == "DNS_NXDOMAIN_OR_SERVFAIL" and e.startswith(f"support@{dom}"))
        ]

        if not raw_verified and not vk_links and not real_emails:
            return None

        return {
            "row": row,
            "domain": dom,
            "vertical": row["vertical"],
            "fault_code": fc,
            "fault_summary": row["fault_summary"],
            "raw_verified": raw_verified,
            "vk_contacts": vk_links,
            "real_emails": real_emails,
            "phones": phones,
        }

    preliminary: List[Dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for item in pool.map(_process_incident, incidents):
            if item:
                preliminary.append(item)

    # Single batch Gemini 3.1 Flash Lite verification across all domains that have TG candidates
    tg_batch = [
        {
            "domain": it["domain"],
            "vertical": it["vertical"],
            "candidates": it["raw_verified"],
        }
        for it in preliminary
        if it["raw_verified"]
    ]
    ai_valid_map = verify_contacts_batch_with_gemini(tg_batch, cfg)

    outreach_targets: List[Dict] = []
    for it in preliminary:
        dom = it["domain"]
        row = it["row"]
        fc = it["fault_code"]
        raw_verified = it["raw_verified"]

        if dom in ai_valid_map:
            by_h = {c["handle"].lower(): c for c in raw_verified}
            verified = [by_h[h] for h in ai_valid_map[dom] if h in by_h]
        else:
            verified = raw_verified

        def _rank(item: Dict[str, str]) -> Tuple[int, int, str]:
            k_rank = 0 if item["kind"] == "DM_USER" else 1
            hl = item["handle"].lower()
            s_rank = (
                0
                if any(w in hl for w in ("sup", "manag", "oper", "help", "admin"))
                else 1
            )
            return (k_rank, s_rank, hl)

        verified.sort(key=_rank)
        verified_handles = [v["handle"] for v in verified]
        vk_links = it["vk_contacts"]
        real_emails = it["real_emails"]

        if not verified and not vk_links and not real_emails:
            continue

        pr = ProbeResult(
            domain=dom,
            vertical=row["vertical"],
            healthy=False,
            fault_code=fc,
            fault_severity=row["fault_severity"],
            fault_summary=row["fault_summary"],
            http_status=row["http_status"] or 0,
            ssl_days_left=row["ssl_days_left"],
            ip_address=row["ip_address"] or "",
            curl_evidence=row["curl_evidence"] or "",
            tg_contacts=verified_handles,
            vk_contacts=vk_links,
            emails=real_emails,
            phones=it["phones"],
            payment_gateways=json.loads(row["payment_gateways"] or "[]"),
            ad_pixels=json.loads(row["ad_pixels"] or "[]"),
        )
        pr.ev_score = compute_ev_score(pr)
        pr.pitch_message = build_pitch_message(pr, partners)

        outreach_targets.append(
            {
                "domain": dom,
                "vertical": row["vertical"],
                "fault_code": fc,
                "fault_summary": row["fault_summary"],
                "ev_score": pr.ev_score,
                "probe_result": pr,
                "verified_contacts": verified,
                "vk_contacts": vk_links,
                "real_emails": real_emails,
                "pitch_message": pr.pitch_message,
                "already_sent": any(
                    (dom, v["handle"].lower()) in already_sent for v in verified
                )
                or any((dom, vk.lower()) in already_sent for vk in vk_links)
                or any((dom, em.lower()) in already_sent for em in real_emails),
            }
        )

    with sqlite3.connect(str(db_path), timeout=30.0) as conn:
        for item in outreach_targets:
            if not item["verified_contacts"]:
                continue
            tgs_json = json.dumps(
                [v["handle"] for v in item["verified_contacts"]], ensure_ascii=False
            )
            conn.execute(
                "UPDATE targets SET tg_contacts = ?, ev_score = ?, pitch_message = ? WHERE domain = ?",
                (tgs_json, item["ev_score"], item["pitch_message"], item["domain"]),
            )
            conn.execute(
                "UPDATE incidents SET tg_contacts = ?, ev_score = ?, pitch_message = ? WHERE domain = ?",
                (tgs_json, item["ev_score"], item["pitch_message"], item["domain"]),
            )

    def _outreach_priority(item: Dict) -> Tuple[int, int, str]:
        fc = item["fault_code"]
        live_crash = (
            0
            if fc
            in (
                "CLOUDFLARE_520",
                "CLOUDFLARE_521",
                "CLOUDFLARE_522",
                "CLOUDFLARE_526",
                "HTTP_500",
                "HTTP_502",
                "HTTP_503",
                "SSL_EXPIRED",
                "SSL_CHAIN_BROKEN",
                "SSL_HOSTNAME_MISMATCH",
                "SSL_EXPIRING_SOON",
                "HTTP_CONNECTION_DEAD",
            )
            else 1
        )
        return (live_crash, -item["ev_score"], item["domain"])

    outreach_targets.sort(key=_outreach_priority)
    return outreach_targets


def send_vk_message(vk_url: str, message: str, cfg: Dict[str, str]) -> Tuple[bool, str]:
    """Sends a message to a VK user or community if VK_ACCESS_TOKEN is configured."""
    token = cfg.get("VK_ACCESS_TOKEN", "").strip()
    if not token:
        return False, "VK_ACCESS_TOKEN not configured"

    slug = vk_url.rstrip("/").split("/")[-1]
    try:
        res_r = requests.get(
            "https://api.vk.com/method/utils.resolveScreenName",
            params={"screen_name": slug, "access_token": token, "v": "5.199"},
            timeout=6.0,
        ).json()
        resp = res_r.get("response")
        if not resp:
            return False, f"Cannot resolve VK slug {slug}"
        obj_type = resp.get("type")
        obj_id = int(resp.get("object_id"))
        peer_id = -obj_id if obj_type == "group" else obj_id
        send_r = requests.post(
            "https://api.vk.com/method/messages.send",
            data={
                "peer_id": peer_id,
                "message": message[:3800],
                "random_id": int(time.time() * 1000) % 2_000_000_000,
                "access_token": token,
                "v": "5.199",
            },
            timeout=6.0,
        ).json()
        if "response" in send_r:
            return True, f"VK peer_id={peer_id}"
        return False, str(send_r.get("error", {}).get("error_msg", "VK API error"))
    except Exception as exc:
        return False, str(exc)


def send_smtp_email(
    to_email: str, domain: str, body: str, cfg: Dict[str, str]
) -> Tuple[bool, str]:
    """Sends an outage diagnostic email via SMTP if SMTP_HOST/USER/PASS are configured."""
    host = cfg.get("SMTP_HOST", "").strip()
    user = cfg.get("SMTP_USER", "").strip()
    passwd = cfg.get("SMTP_PASS", "").strip()
    port = int(cfg.get("SMTP_PORT", "465") or 465)
    if not (host and user and passwd):
        return False, "SMTP not configured"

    msg = EmailMessage()
    msg["Subject"] = f"Срочно: технический сбой на {domain} (диагностика)"
    msg["From"] = user
    msg["To"] = to_email
    msg.set_content(body)
    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=10) as srv:
                srv.login(user, passwd)
                srv.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=10) as srv:
                srv.starttls()
                srv.login(user, passwd)
                srv.send_message(msg)
        return True, f"SMTP sent to {to_email}"
    except Exception as exc:
        return False, str(exc)


async def execute_multi_channel_outreach(
    targets: List[Dict],
    cfg: Optional[Dict[str, str]] = None,
    db_path: Path = DEFAULT_DB_PATH,
    max_human_dms: int = 8,
    max_bot_dms: int = 25,
    dry_run: bool = False,
) -> Dict[str, List[Dict]]:
    """
    Sends AI-crafted outreach messages across Telegram MTProto, VK API (if configured),
    and SMTP Email (if configured), with anti-flood protection and SQLite deduplication.
    """
    cfg = cfg or load_env_config()
    partners = load_partners()
    summary: Dict[str, List[Dict]] = {"sent": [], "skipped": [], "errors": []}
    if dry_run:
        return summary

    import sys

    venv_site = "/root/.gemini/antigravity-cli/scratch/ghostlink-radar/.venv/lib/python3.12/site-packages"
    if os.path.exists(venv_site) and venv_site not in sys.path:
        sys.path.insert(0, venv_site)

    from telethon import TelegramClient
    from telethon.crypto import AuthKey
    from telethon.errors import FloodWaitError, PeerFloodError
    from telethon.sessions import StringSession

    session_path = cfg.get("TG_SESSION_PATH", "/tmp/ghostlink_tg_session")
    session_file = (
        session_path if session_path.endswith(".session") else f"{session_path}.session"
    )
    session_obj = session_path
    if os.path.exists(session_file):
        try:
            ro_conn = sqlite3.connect(f"file:{session_file}?mode=ro", uri=True)
            row = ro_conn.execute(
                "SELECT dc_id, server_address, port, auth_key FROM sessions"
            ).fetchone()
            ro_conn.close()
            if row and row[3]:
                ss = StringSession()
                ss.set_dc(row[0], row[1], row[2])
                ss.auth_key = AuthKey(data=row[3])
                session_obj = ss
        except Exception:
            pass

    now_iso = lambda: dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    human_sent = 0
    bot_sent = 0
    peer_flood_tripped = False

    try:
        client = TelegramClient(
            session_obj,
            API_ID,
            API_HASH,
            device_model="Desktop",
            system_version="Linux",
        )
        await client.connect()
        tg_ok = await client.is_user_authorized()
        if not tg_ok:
            summary["errors"].append(
                {"domain": "SYSTEM", "error": "MTProto session is not authorized"}
            )

        for item in targets:
            if item.get("already_sent"):
                summary["skipped"].append(item)
                continue

            dom = item["domain"]
            fc = item["fault_code"]
            pr: ProbeResult = item["probe_result"]
            delivered_tg = False

            # 1. Telegram MTProto delivery
            if tg_ok:
                for c in item["verified_contacts"]:
                    handle = c["handle"]
                    kind = c["kind"]
                    title = c["title"]

                    if kind == "SUPPORT_BOT":
                        if bot_sent >= max_bot_dms:
                            continue
                        try:
                            pitch = craft_pitch_with_gemini(
                                pr, handle, "Telegram Support Bot", partners, cfg
                            )
                            entity = await client.get_entity(handle)
                            await client.send_message(entity, "/start")
                            await asyncio.sleep(1.0)
                            await client.send_message(entity, pitch, link_preview=False)
                            bot_sent += 1
                            delivered_tg = True
                            with sqlite3.connect(str(db_path), timeout=30.0) as conn:
                                conn.execute(
                                    """
                                    INSERT OR REPLACE INTO outreach_log
                                    (domain, fault_code, target_handle, handle_type, handle_title, status, sent_at)
                                    VALUES (?, ?, ?, ?, ?, 'SENT', ?)
                                    """,
                                    (dom, fc, handle, kind, title, now_iso()),
                                )
                            summary["sent"].append(
                                {
                                    "domain": dom,
                                    "fault_code": fc,
                                    "handle": handle,
                                    "kind": kind,
                                    "title": title,
                                }
                            )
                            await asyncio.sleep(1.8)
                            break
                        except Exception as exc:
                            summary["errors"].append(
                                {
                                    "domain": dom,
                                    "handle": handle,
                                    "error": f"{type(exc).__name__}: {str(exc)[:80]}",
                                }
                            )

                    elif kind == "DM_USER":
                        if peer_flood_tripped or human_sent >= max_human_dms:
                            continue
                        try:
                            pitch = craft_pitch_with_gemini(
                                pr, handle, "Telegram ЛС", partners, cfg
                            )
                            entity = await client.get_entity(handle)
                            await client.send_message(entity, pitch, link_preview=False)
                            human_sent += 1
                            delivered_tg = True
                            with sqlite3.connect(str(db_path), timeout=30.0) as conn:
                                conn.execute(
                                    """
                                    INSERT OR REPLACE INTO outreach_log
                                    (domain, fault_code, target_handle, handle_type, handle_title, status, sent_at)
                                    VALUES (?, ?, ?, ?, ?, 'SENT', ?)
                                    """,
                                    (dom, fc, handle, kind, title, now_iso()),
                                )
                            summary["sent"].append(
                                {
                                    "domain": dom,
                                    "fault_code": fc,
                                    "handle": handle,
                                    "kind": kind,
                                    "title": title,
                                }
                            )
                            await asyncio.sleep(5.0)
                            break
                        except PeerFloodError:
                            peer_flood_tripped = True
                            summary["errors"].append(
                                {
                                    "domain": dom,
                                    "handle": handle,
                                    "error": "PeerFloodError (Anti-Spam limit on cold human DMs; continuing with Support Bots)",
                                }
                            )
                        except FloodWaitError as fw:
                            peer_flood_tripped = True
                            summary["errors"].append(
                                {
                                    "domain": dom,
                                    "handle": handle,
                                    "error": f"FloodWaitError ({fw.seconds}s)",
                                }
                            )
                        except Exception as exc:
                            summary["errors"].append(
                                {
                                    "domain": dom,
                                    "handle": handle,
                                    "error": f"{type(exc).__name__}: {str(exc)[:80]}",
                                }
                            )

            # 2. VK API delivery (if VK_ACCESS_TOKEN is configured and no TG was sent)
            if not delivered_tg and item["vk_contacts"] and cfg.get("VK_ACCESS_TOKEN"):
                vk_url = item["vk_contacts"][0]
                pitch = craft_pitch_with_gemini(
                    pr, vk_url, "VK Сообщения", partners, cfg
                )
                ok_vk, info_vk = send_vk_message(vk_url, pitch, cfg)
                if ok_vk:
                    with sqlite3.connect(str(db_path), timeout=30.0) as conn:
                        conn.execute(
                            """
                            INSERT OR REPLACE INTO outreach_log
                            (domain, fault_code, target_handle, handle_type, handle_title, status, sent_at)
                            VALUES (?, ?, ?, 'VK_DM', ?, 'SENT', ?)
                            """,
                            (dom, fc, vk_url, info_vk, now_iso()),
                        )
                    summary["sent"].append(
                        {
                            "domain": dom,
                            "fault_code": fc,
                            "handle": vk_url,
                            "kind": "VK_DM",
                            "title": info_vk,
                        }
                    )

            # 3. SMTP Email delivery (if SMTP_* is configured and no TG/VK was sent)
            if (
                not delivered_tg
                and item["real_emails"]
                and cfg.get("SMTP_HOST")
                and cfg.get("SMTP_USER")
            ):
                to_em = item["real_emails"][0]
                pitch = craft_pitch_with_gemini(pr, to_em, "Email", partners, cfg)
                ok_em, info_em = send_smtp_email(to_em, dom, pitch, cfg)
                if ok_em:
                    with sqlite3.connect(str(db_path), timeout=30.0) as conn:
                        conn.execute(
                            """
                            INSERT OR REPLACE INTO outreach_log
                            (domain, fault_code, target_handle, handle_type, handle_title, status, sent_at)
                            VALUES (?, ?, ?, 'EMAIL', ?, 'SENT', ?)
                            """,
                            (dom, fc, to_em, info_em, now_iso()),
                        )
                    summary["sent"].append(
                        {
                            "domain": dom,
                            "fault_code": fc,
                            "handle": to_em,
                            "kind": "EMAIL",
                            "title": info_em,
                        }
                    )

        await client.disconnect()
    except Exception as outer_exc:
        summary["errors"].append(
            {
                "domain": "SYSTEM",
                "handle": "MTProto",
                "error": f"{type(outer_exc).__name__}: {str(outer_exc)[:120]}",
            }
        )

    return summary


def send_telegram_summary_to_owner(
    outreach_targets: List[Dict],
    summary: Dict[str, List[Dict]],
    cfg: Optional[Dict[str, str]] = None,
) -> bool:
    cfg = cfg or load_env_config()
    bot_token = cfg.get("SNIPER_BOT_TOKEN") or cfg.get("ALERT_BOT_TOKEN")
    chat_id = cfg.get("SNIPER_CHAT_ID") or cfg.get("ALERT_CHAT_ID")
    if not bot_token or not chat_id:
        return False

    sent_list = summary.get("sent", [])
    lines = [
        "🎯 <b>Outage-Sniper: Авто-Рассылка (Gemini 3.1 + MTProto)</b>",
        f"• Верифицировано реальных контактов по авариям: <b>{len(outreach_targets)}</b>",
        f"• Автоматически отправлено из твоего Telegram: <b>{len(sent_list)}</b> диалогов",
        "",
    ]
    if sent_list:
        lines.append("<b>✅ Отправленные сообщения (уже в твоих диалогах):</b>")
        for idx, s in enumerate(sent_list[:20], 1):
            badge = {
                "SUPPORT_BOT": "🤖 Бот",
                "DM_USER": "👤 Саппорт",
                "VK_DM": "🔵 ВК",
                "EMAIL": "📧 Email",
            }.get(s["kind"], s["kind"])
            lines.append(
                f"{idx}. <code>{html.escape(s['domain'])}</code> ({html.escape(s['fault_code'])}) → {html.escape(s['handle'])} [{badge}]"
            )
        lines.append("")

    remaining = [
        t
        for t in outreach_targets
        if t["domain"] not in {s["domain"] for s in sent_list}
        and not t.get("already_sent")
    ]
    if remaining:
        lines.append("<b>📋 Следующая очередь ЛПР (TG / VK / Email):</b>")
        for idx, r in enumerate(remaining[:12], 1):
            if r["verified_contacts"]:
                c = r["verified_contacts"][0]
                ch_str = f"{c['handle']} ({c['title'][:22]})"
            elif r["vk_contacts"]:
                ch_str = r["vk_contacts"][0]
            else:
                ch_str = r["real_emails"][0]
            lines.append(
                f"{idx}. <code>{html.escape(r['domain'])}</code> ({html.escape(r['fault_code'])}) → {html.escape(ch_str)}"
            )

    try:
        resp = requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": "\n".join(lines)[:4090],
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=10,
        )
        return resp.status_code == 200
    except Exception:
        return False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Autonomous Gemini 3.1 Contact Verifier & Multi-Channel Outreach Dispatcher"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Verify & AI-filter contacts only without sending messages",
    )
    parser.add_argument(
        "--max-human-dms",
        type=int,
        default=6,
        help="Max cold DMs to human @support accounts per batch",
    )
    parser.add_argument(
        "--max-bot-dms",
        type=int,
        default=25,
        help="Max DMs to official @*_bot support/exchanger bots per batch",
    )
    args = parser.parse_args()

    cfg = load_env_config()
    print(
        f"[1/3] Running Deep Contact Discovery + Gemini ({cfg.get('GEMINI_MODEL', 'gemini-3.1-flash-lite-preview')}) Verification..."
    )
    targets = discover_verified_contacts_for_outages(cfg=cfg)
    print(
        f"      Verified {len(targets)} outage domains with genuine TG / VK / Email contacts:"
    )
    for idx, t in enumerate(targets, 1):
        tg_str = ", ".join(
            f"{c['handle']} [{c['kind']}: {c['title']}]" for c in t["verified_contacts"]
        )
        vk_str = f" | VK: {', '.join(t['vk_contacts'])}" if t["vk_contacts"] else ""
        em_str = f" | Email: {', '.join(t['real_emails'])}" if t["real_emails"] else ""
        print(
            f"  {idx:2d}. {t['domain']:25s} | {t['fault_code']:24s} | EV={t['ev_score']} -> {tg_str}{vk_str}{em_str}"
        )

    if args.dry_run:
        print("[2/3] Dry-run mode enabled: skipping message dispatch.")
        return

    print(
        f"[2/3] Executing automated multi-channel outreach (max_bot_dms={args.max_bot_dms}, max_human_dms={args.max_human_dms})..."
    )
    summary = asyncio.run(
        execute_multi_channel_outreach(
            targets=targets,
            cfg=cfg,
            max_human_dms=args.max_human_dms,
            max_bot_dms=args.max_bot_dms,
            dry_run=False,
        )
    )
    print(
        f"      Sent: {len(summary['sent'])} | Skipped (already sent): {len(summary['skipped'])} | Errors/Limits: {len(summary['errors'])}"
    )
    for s in summary["sent"]:
        print(
            f"      ✅ SENT -> {s['domain']} ({s['fault_code']}) via {s['handle']} [{s['kind']}]"
        )
    for e in summary["errors"]:
        print(
            f"      ⚠️ NOTE -> {e.get('domain')} ({e.get('handle')}): {e.get('error')}"
        )

    print("[3/3] Pushing summary notification to owner's Telegram bot...")
    notified = send_telegram_summary_to_owner(targets, summary, cfg=cfg)
    print(f"      Owner Telegram notified: {notified}")


if __name__ == "__main__":
    main()
