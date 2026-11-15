#!/usr/bin/env python3
"""
sniper_daemon.py: Continuous 24/7 Autonomous B2B Outage Radar & Auto-Outreach Daemon.

Polls all registered commercial targets in `sniper.db` every N seconds (default: 180s / 3 min),
executes Double-Tap + Multi-Geo verification on any newly downed site, verifies real TG/VK/Email
contacts with Gemini 3.1 Flash Lite, sends personalized outreach automatically via MTProto/VK/SMTP,
and pushes a live summary card to your personal Telegram via Bot API.
"""

from __future__ import annotations

import argparse
import asyncio
import time
from typing import List, Tuple

import requests

from auto_outreach import (
    discover_verified_contacts_for_outages,
    execute_multi_channel_outreach,
    load_env_config,
    send_telegram_summary_to_owner,
)
from outage_sniper import OutageSniperDB, ProbeResult, run_double_tap_scan


def send_telegram_alert(bot_token: str, chat_id: str, res: ProbeResult) -> bool:
    """Sends a formatted incident card to the operator's Telegram chat."""
    tg_links = ", ".join(res.tg_contacts[:4]) if res.tg_contacts else "Не найден"
    vk_links = ", ".join(res.vk_contacts[:2]) if res.vk_contacts else "—"
    em_links = ", ".join(res.emails[:2]) if res.emails else "Не найден"
    text = (
        f"🎯 <b>НОВЫЙ B2B-ЛИД В МОМЕНТ ПАДЕНИЯ ({res.ev_score}/100)</b>\n\n"
        f"🌐 <b>Домен:</b> <code>{res.domain}</code> ({res.vertical})\n"
        f"⚠️ <b>Сбой:</b> <code>{res.fault_code}</code>\n"
        f"📋 <b>Диагноз:</b> {res.fault_summary}\n"
        f"💬 <b>Telegram:</b> {tg_links}\n"
        f"🔵 <b>VK:</b> {vk_links}\n"
        f"📧 <b>Email:</b> <code>{em_links}</code>"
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


def run_daemon(
    interval_sec: int = 180,
    workers: int = 60,
    once: bool = False,
    auto_send: bool = True,
    max_human_dms: int = 5,
    max_bot_dms: int = 20,
) -> None:
    db = OutageSniperDB()
    cfg = load_env_config()
    bot_token = cfg.get("SNIPER_BOT_TOKEN") or cfg.get("ALERT_BOT_TOKEN", "")
    chat_id = cfg.get("SNIPER_CHAT_ID") or cfg.get("ALERT_CHAT_ID", "")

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
            db=db, targets=targets, workers=workers, double_tap_delay=1.0
        )
        elapsed = time.monotonic() - t0
        print(
            f"[daemon] Cycle finished in {elapsed:.1f}s — active confirmed outages: {len(outages)}"
        )

        new_outages = [
            r for r in outages if (r.domain, r.fault_code) not in notified_incidents
        ]
        for r in new_outages:
            notified_incidents.add((r.domain, r.fault_code))

        if auto_send and new_outages:
            print(
                f"[daemon] Verifying real contacts with Gemini 3.1 & dispatching auto-outreach for {len(new_outages)} new outages..."
            )
            verified_targets = discover_verified_contacts_for_outages(cfg=cfg)
            summary = asyncio.run(
                execute_multi_channel_outreach(
                    targets=verified_targets,
                    cfg=cfg,
                    max_human_dms=max_human_dms,
                    max_bot_dms=max_bot_dms,
                    dry_run=False,
                )
            )
            send_telegram_summary_to_owner(verified_targets, summary, cfg=cfg)
        elif bot_token and chat_id:
            for r in new_outages[:10]:
                send_telegram_alert(bot_token, chat_id, r)

        if once:
            break
        sleep_for = max(5.0, interval_sec - elapsed)
        time.sleep(sleep_for)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="24/7 Real-Time B2B Outage Lead Sniper & Auto-Outreach Daemon"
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
        default=60,
        help="Concurrent worker threads (default: 60)",
    )
    parser.add_argument(
        "--once", action="store_true", help="Run a single scan cycle and exit"
    )
    parser.add_argument(
        "--no-auto-send",
        action="store_true",
        help="Only alert owner in Telegram without auto-sending MTProto/VK/Email messages",
    )
    args = parser.parse_args()
    run_daemon(
        interval_sec=args.interval,
        workers=args.workers,
        once=args.once,
        auto_send=not args.no_auto_send,
    )
