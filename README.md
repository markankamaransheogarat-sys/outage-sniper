# 🎯 `outage-sniper` — Real-Time B2B Outage & Revenue-Leak Lead Sniper

High-concurrency 7-Layer diagnostic radar that monitors hundreds/thousands of commercial websites, crypto exchangers, e-commerce stores, and payment gateways 24/7, pre-caches decision-maker Telegram `@usernames` **before** an outage occurs, and generates instant technical diagnostic alerts with independent Multi-Geo proof links (`check-host.net`) within minutes of a crash.

---

## ⚡ Architecture & 7-Layer Diagnostic Pipeline

```
[1. 7-Source Massive Commercial Target Harvester (~3,000 Targets)]
  • E-Mon.cc (340+ direct crypto exchangers with USD reserves)
  • Pro-Obmen.ru (290+ commercial crypto exchangers via /link/goexchange/<id> with RUB reserves)
  • Kurs.Expert (335+ direct commercial crypto exchangers)
  • BestChange.ru (640+ exchangers with live status tracking)
  • RapidDNS Commercial Clusters (1,390+ InSales, 1C-Bitrix, Tilda stores & GetCourse online schools)
  • URLScan.io Tech-Stack API (820+ active commercial stores, payment gateways & DDoS-Guard/Qrator clients)
  • Curated High-Risk Payment Gateways, Digital Marketplaces & SaaS Infrastructure
                         │
                         ▼
[2. Pre-Outage Contact & Tech-Stack Vault (SQLite sniper.db)]
  • Pre-scrapes & permanently caches while targets are HEALTHY:
    - Direct Telegram handles (@support, @admin, @owner)
    - Emails, phones, payment gateways (YooKassa, CloudPayments, Robokassa, CryptoCloud, etc.)
    - Active ad-spend pixels (Yandex.Metrika, VK Pixel, GTM)
  • Active OSINT Fallback Resolver:
    - When a site is ALREADY down on first sight, probes t.me/<slug> bio & aggregator profiles
      to recover the owner's Telegram handle even when the website returns 502/NXDOMAIN!
                         │
                         ▼
[3. 7-Layer Diagnostic Probe Engine]
  • L1: DNS Resolution (NXDOMAIN / SERVFAIL)
  • L2: Raw TCP + X.509 Certificate Forensics (unverified DER -> OpenSSL decoding for exact expiration)
  • L3: HTTP & Edge Upstream Status (Cloudflare 520-526, Nginx 500/502/503/504, Hosting Suspended)
  • L4: Silent "Soft-500" Crash Detector on HTTP 200 (MySQL/Postgres/Bitrix DB crashes, Redis, PHP Fatal)
  • L5: Payment Gateway & Ad-Spend Pixel Fingerprinting
  • L6: Double-Tap Confirmation State Machine (eliminates transient 1-second network blips)
  • L7: Multi-Geo Split-Horizon Verifier (RU + EU nodes via check-host.net API)
    - Eliminates 100% of DDoS-Guard / Qrator subnet false positives
    - Detects RKN / TSPU blocks (where EU = 200 OK, RU = Timeout/Reset)
    - Generates permanent independent proof URL: https://check-host.net/check-report/<id>
```

---

## 🚀 Quick Start

```bash
# 1. Run unit & integration test suite
python3 -m unittest discover -v

# 2. Execute a full harvest + 7-layer Double-Tap & Multi-Geo battle scan
python3 live_battle_scan.py

# 3. Run the 24/7 continuous daemon (scans every 180 seconds + pushes alerts to Telegram)
export SNIPER_BOT_TOKEN="123456:AAH..."
export SNIPER_CHAT_ID="your_chat_id"
python3 sniper_daemon.py --interval 180 --workers 30
```

## 📂 Generated Artifacts
- `sniper.db` — SQLite database storing target states, pre-cached Telegram contacts, SSL expiration countdowns, and confirmed incidents.
- `live_outage_leads_report.md` — Ranked B2B outage leads with EV Score (`0-100`), clickable Telegram `@handles`, USD reserves, independent Multi-Geo proof links, and ready-to-send DevOps pitch messages.
- `pre_cached_targets_vault.md` — Pre-cached contact and tech-stack vault of live commercial targets.
- `partner_offers.json` — Configurable turnkey DevOps SLA & B2B affiliate failover links.
