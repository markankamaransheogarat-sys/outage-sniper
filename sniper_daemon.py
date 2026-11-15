#!/usr/bin/env python3
"""
sniper_daemon.py: Continuous 24/7 B2B Outage Radar Daemon.

Polls all registered commercial targets in `sniper.db` every N seconds (default: 180s / 3 min),
executes Double-Tap verification on any newly downed site, and optionally pushes instant
outage lead cards with 1-click @username contact links to your personal Telegram via Bot API.
"""

from __future__ import annotations

import argparse
import os
import time
from typing import List, Tuple

import requests

from outage_sniper import OutageSniperDB, ProbeResult, run_double_tap_scan


def send_telegram_alert(bot_token: str, chat_id: str, res: ProbeResult) -> bool:
    """Sends a formatted incident card to the operator's Telegram chat."""
    tg_links = ", ".join(res.tg_contacts[:4]) if res.tg_contacts else "Не найден"
    em_links = ", ".join(res.emails[:2]) if res.emails else "Не найден"
    text = (
        f"🎯 <b>НОВЫЙ B2B-ЛИД В МОМЕНТ ПАДЕНИЯ ({res.ev_score}/100)</b>\n\n"
        f"🌐 <b>Домен:</b> <code>{res.domain}</code> ({res.vertical})\n"
        f"⚠️ <b>Сбой:</b> <code>{res.fault_code}</code>\n"
        f"📋 <b>Диагноз:</b> {res.fault_summary}\n"
        f"💬 <b>Telegram ЛПР/Саппорта:</b> {tg_links}\n"
        f"📧 <b>Email:</b> <code>{em_links}</code>\n\n"
        f"<b>Готовый оффер для отправки:</b>\n"
        f"<pre>{res.pitch_message}</pre>"
    )
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text[:4090],
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=8.0,
        )
        return r.status_code == 200
    except Exception:
        return False


def run_daemon(interval_sec: int = 180, workers: int = 25, once: bool = False) -> None:
    db = OutageSniperDB()
    bot_token = os.environ.get("SNIPER_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("SNIPER_CHAT_ID", "").strip()

    notified_incidents = set()

    while True:
        t0 = time.monotonic()
        with db._connect() as conn:
            rows = conn.execute("SELECT domain, vertical FROM targets").fetchall()
        targets: List[Tuple[str, str]] = [(r["domain"], r["vertical"]) for r in rows]

        if not targets:
            print(
                "[daemon] No targets in sniper.db yet. Run live_battle_scan.py first."
            )
            if once:
                break
            time.sleep(interval_sec)
            continue

        print(f"[daemon] Scanning {len(targets)} targets ({workers} workers)...")
        outages = run_double_tap_scan(
            db=db, targets=targets, workers=workers, double_tap_delay=1.5
        )
        elapsed = time.monotonic() - t0
        print(
            f"[daemon] Cycle finished in {elapsed:.1f}s — active confirmed outages: {len(outages)}"
        )

        for r in outages:
            key = (r.domain, r.fault_code)
            if key not in notified_incidents:
                notified_incidents.add(key)
                if bot_token and chat_id:
                    send_telegram_alert(bot_token, chat_id, r)

        if once:
            break
        sleep_for = max(5.0, interval_sec - elapsed)
        time.sleep(sleep_for)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="24/7 Real-Time B2B Outage Lead Sniper Daemon"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=180,
        help="Scan interval in seconds (default: 180)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=25,
        help="Concurrent worker threads (default: 25)",
    )
    parser.add_argument(
        "--once", action="store_true", help="Run a single scan cycle and exit"
    )
    args = parser.parse_args()
    run_daemon(interval_sec=args.interval, workers=args.workers, once=args.once)
