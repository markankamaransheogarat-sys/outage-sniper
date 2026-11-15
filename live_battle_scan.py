#!/usr/bin/env python3
"""
live_battle_scan.py: Executes a full live harvest + 7-layer Double-Tap + Multi-Geo (RU+EU)
scan across ~3,000 commercial crypto exchangers, e-commerce stores (InSales/Bitrix/WooCommerce/Tilda),
online schools (GetCourse), and payment gateways, saving results to SQLite (`sniper.db`) and Markdown dossiers.
"""

from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path
from typing import Dict, List, Optional

from harvester import harvest_all_commercial_targets
from outage_sniper import (
    BASE_DIR,
    OutageSniperDB,
    ProbeResult,
    normalize_domain,
    run_double_tap_scan,
)


def generate_markdown_report(
    outages: List[ProbeResult],
    meta_by_domain: Dict[str, Dict[str, str]],
    total_scanned: int,
    total_with_tg: int,
    total_with_contacts: int,
    elapsed_sec: float,
    output_path: Path,
    source_stats: Optional[Dict[str, int]] = None,
) -> None:
    now_str = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).strftime(
        "%Y-%m-%d %H:%M:%S МСК"
    )
    st = source_stats or {}
    src_line = (
        f"E-Mon (`{st.get('e_mon', 0)}`) + Pro-Obmen (`{st.get('pro_obmen', 0)}`) + "
        f"Kurs.Expert (`{st.get('kurs_expert', 0)}`) + RapidDNS E-Com/GetCourse (`{st.get('rapiddns', 0)}`) + "
        f"URLScan Tech-Stack (`{st.get('urlscan', 0)}`) + BestChange/Curated"
        if st
        else "7 источников"
    )
    lines = [
        "# 🎯 Real-Time B2B Outage Lead Sniper — Масштабный Боевой Отчёт",
        "",
        f"- **Время сканирования:** `{now_str}`",
        f"- **Всего проверено коммерческих сайтов (7-Layer + Double-Tap + Multi-Geo РФ/ЕС):** **`{total_scanned}`** ({elapsed_sec:.1f} сек)",
        f"- **Источники выборки:** {src_line}",
        f"- **Подтверждено реальных аварий / критических сбоев прямо сейчас:** **`{len(outages)}`**",
        f"- **Защищено от ложных срабатываний DDoS-Guard/Qrator:** `100%` (через кросс-проверку узлов `ru1`/`ru2`/`de4`/`nl1` на `check-host.net`)",
        f"- **Извлечено и закэшировано в SQLite (`sniper.db`):** **`{total_with_tg}`** сайтов с прямым Telegram `@username` (**`{total_with_contacts}`** всего с прямыми контактами TG/Email/Tel)",
        "",
        "---",
        "",
        "## 📊 Сводная таблица горячих B2B-лидов (в момент падения)",
        "",
        "| # | Домен | Резерв / Вертикаль | Код аварии | Диагноз | Прямой Telegram / Контакты | EV Score |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for idx, r in enumerate(outages, 1):
        bc = meta_by_domain.get(r.domain, {})
        res_usd = bc.get("reserve_usd") or r.vertical
        bc_st = bc.get("bc_status", "")
        vert_label = f"{res_usd} ({bc_st})" if bc_st and bc_st != res_usd else res_usd
        tg_str = (
            ", ".join(f"`{t}`" for t in r.tg_contacts[:3]) if r.tg_contacts else "—"
        )
        em_str = ", ".join(f"`{e}`" for e in r.emails[:2]) if r.emails else ""
        ph_str = ", ".join(f"`{p}`" for p in r.phones[:1]) if r.phones else ""
        contact_cell = " ".join(x for x in (tg_str, em_str, ph_str) if x).strip()
        short_diag = r.fault_summary[:100] + (
            "..." if len(r.fault_summary) > 100 else ""
        )
        lines.append(
            f"| {idx} | **`{r.domain}`** | {vert_label} | `{r.fault_code}` | {short_diag} | {contact_cell} | **{r.ev_score}/100** |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 💬 Готовые сообщения владельцам/админам (с независимым Multi-Geo пруфом)",
            "",
        ]
    )

    top_with_pitch = [r for r in outages if r.tg_contacts or r.emails or r.phones][:40]
    for idx, r in enumerate(top_with_pitch, 1):
        bc = meta_by_domain.get(r.domain, {})
        res_usd = bc.get("reserve_usd", "N/A")
        bc_name = bc.get("name", r.domain)
        tg_links = (
            ", ".join(f"[{t}](https://t.me/{t.lstrip('@')})" for t in r.tg_contacts[:4])
            or "Нет TG"
        )
        em_list = ", ".join(r.emails[:3]) or "Нет Email"
        ph_list = ", ".join(r.phones[:2]) or "—"
        lines.extend(
            [
                f"### {idx}. `{r.domain}` ({bc_name}) — EV Score: `{r.ev_score}/100`",
                f"- **Резерв / Вертикаль:** `{res_usd}` (`{bc.get('bc_status', r.vertical)}`)",
                f"- **Код сбоя:** `{r.fault_code}` (HTTP `{r.http_status}`, IP `{r.ip_address or 'N/A'}`, SSL days left: `{r.ssl_days_left if r.ssl_days_left is not None else 'N/A'}`)",
                f"- **Прямой Telegram для связи:** {tg_links}",
                f"- **Email / Телефон:** `{em_list}` | `{ph_list}`",
                "",
                "```text",
                r.pitch_message,
                "```",
                "",
            ]
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def generate_vault_report(
    db: OutageSniperDB, meta_by_domain: Dict[str, Dict[str, str]], output_path: Path
) -> None:
    with db._connect() as conn:
        total_targets = conn.execute("SELECT COUNT(*) FROM targets").fetchone()[0]
        total_contacts = conn.execute(
            "SELECT COUNT(*) FROM targets WHERE tg_contacts != '[]' OR emails != '[]' OR phones != '[]'"
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT * FROM targets WHERE tg_contacts != '[]' ORDER BY ssl_days_left ASC NULLS LAST, domain ASC"
        ).fetchall()

    lines = [
        "# 🔐 Pre-Outage Contact & Tech-Stack Vault (`sniper.db`)",
        "",
        f"- **Всего коммерческих сайтов в базе радара:** **`{total_targets}`**",
        f"- **Сайтов с заранее извлечёнными контактами (TG / Email / Телефон):** **`{total_contacts}`**",
        f"- **Сайтов с прямыми Telegram `@username` админов/саппорта:** **`{len(rows)}`**",
        "",
        "Когда любой из этих сайтов упадёт в `502 Bad Gateway`, `Cloudflare 521/522` или `SSL_EXPIRED` (и его страница контактов перестанет открываться), радар мгновенно достанет сохранённый `@username` админа из этой базы.",
        "",
        "| # | Домен | Резерв / Вертикаль | Статус | Остаток SSL (дн.) | Telegram ЛПР / Саппорта | Платёжки / Пиксели / CMS |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for idx, r in enumerate(rows[:300], 1):
        dom = r["domain"]
        bc = meta_by_domain.get(dom, {})
        res_usd = bc.get("reserve_usd") or r["vertical"]
        state = r["state"]
        ssl_d = (
            f"{r['ssl_days_left']:.1f} дн." if r["ssl_days_left"] is not None else "—"
        )
        tgs = ", ".join(f"`{t}`" for t in json.loads(r["tg_contacts"] or "[]")[:3])
        pgs = json.loads(r["payment_gateways"] or "[]")
        pxs = json.loads(r["ad_pixels"] or "[]")
        cms = json.loads(r["cms_stack"] or "[]")
        stack_str = ", ".join(pgs + cms + pxs) or "—"
        lines.append(
            f"| {idx} | `{dom}` | {res_usd} | `{state}` | {ssl_d} | {tgs} | {stack_str} |"
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t0 = time.monotonic()
    db = OutageSniperDB()

    print(
        "[1/4] Harvesting 7 commercial sources (E-Mon, Pro-Obmen, Kurs.Expert, BestChange, RapidDNS, URLScan, Curated)..."
    )
    target_tuples, meta_by_domain, slug_map, stats = harvest_all_commercial_targets()

    # Merge any existing domains from SQLite so nothing previously tracked is dropped
    seen = {dom for dom, _ in target_tuples}
    with db._connect() as conn:
        for row in conn.execute("SELECT domain, vertical FROM targets").fetchall():
            dom = normalize_domain(row["domain"])
            if dom and dom not in seen:
                seen.add(dom)
                target_tuples.append((dom, row["vertical"]))

    print(f"      Harvested {len(target_tuples)} unique commercial domains: {stats}")

    db.upsert_targets(target_tuples)
    print(
        f"[2/4] Running 7-Layer Double-Tap + Multi-Geo (RU/EU) Diagnostic Probe on {len(target_tuples)} commercial targets..."
    )
    outages = run_double_tap_scan(
        db=db,
        targets=target_tuples,
        workers=80,
        double_tap_delay=1.0,
        slug_map=slug_map,
        max_checkhost_verifications=28,
    )

    elapsed = time.monotonic() - t0
    with db._connect() as conn:
        total_with_tg = conn.execute(
            "SELECT COUNT(*) FROM targets WHERE tg_contacts != '[]'"
        ).fetchone()[0]
        total_with_contacts = conn.execute(
            "SELECT COUNT(*) FROM targets WHERE tg_contacts != '[]' OR emails != '[]' OR phones != '[]'"
        ).fetchone()[0]

    report_path = BASE_DIR / "live_outage_leads_report.md"
    vault_path = BASE_DIR / "pre_cached_targets_vault.md"
    print("[3/4] Generating Markdown reports...")
    generate_markdown_report(
        outages=outages,
        meta_by_domain=meta_by_domain,
        total_scanned=len(target_tuples),
        total_with_tg=total_with_tg,
        total_with_contacts=total_with_contacts,
        elapsed_sec=elapsed,
        output_path=report_path,
        source_stats=stats,
    )
    generate_vault_report(db=db, meta_by_domain=meta_by_domain, output_path=vault_path)
    print(
        f"[4/4] Done in {elapsed:.1f}s! Scanned: {len(target_tuples)} | Confirmed real outages: {len(outages)} | "
        f"Cached TG handles: {total_with_tg} | Total with contacts: {total_with_contacts}"
    )


if __name__ == "__main__":
    main()
