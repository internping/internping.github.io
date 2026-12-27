#!/usr/bin/env python3
"""Fetch live verified internship & pay/H-1B data from internping.com and render README.md + index.html."""
from __future__ import annotations

import html
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "InternPing-OpenIndex-Bot/1.0 (+https://internping.com)"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    stats = fetch_json("https://internping.com/api/stats")
    insights = fetch_json("https://internping.com/api/insights")
    jobs_res = fetch_json("https://internping.com/api/internships?limit=25&sort_by=latest")
    jobs = jobs_res.get("items") or jobs_res.get("data") or []

    total = stats.get("total_internships") or insights.get("total_active") or len(jobs)
    companies_cnt = stats.get("companies_count") or 500
    comp = insights.get("compensation_overall") or {}
    median_pay = comp.get("median_hourly") or comp.get("median") or 47

    md_rows = []
    html_rows = []
    for j in jobs[:25]:
        company = str(j.get("company") or "").strip()
        title = str(j.get("role") or j.get("title") or "Internship").strip()
        loc = str(j.get("location") or "US").strip()
        jid = j.get("id")
        link = f"https://internping.com/jobs/{jid}" if jid else "https://internping.com/"
        pay = j.get("salary") or (f"${j['salary_min']}-${j['salary_max']}/hr" if j.get("salary_min") else "Disclosed in JD")
        visa_raw = str(j.get("visa_status") or "not_specified")
        visa = {"sponsor_ok": "Sponsor OK", "no_sponsor": "No Sponsor", "us_citizen": "US Citizen", "not_specified": "Check JD"}.get(visa_raw, visa_raw)
        md_rows.append(f"| **{company}** | [{title}]({link}) | {loc} | {pay} | {visa} |")
        html_rows.append(
            f"<tr><td><strong>{html.escape(company)}</strong></td>"
            f"<td><a href=\"{html.escape(link)}\">{html.escape(title)}</a></td>"
            f"<td>{html.escape(loc)}</td><td>{html.escape(str(pay))}</td><td>{html.escape(visa)}</td></tr>"
        )

    readme = f"""# Summer 2027 Tech, AI & Quant Internships (Verified Daily)

> Live open mirror powered by **[InternPing](https://internping.com/)** · Last refreshed: `{now}`  
> Tracking **{total:,} verified active roles** across **{companies_cnt} direct employers** · Disclosed hourly pay median: **${median_pay}/hr** · 100% ATS-verified dead-link pruning · USCIS FY2020–FY2025 H-1B sponsorship context.

## Quick Browse & Feeds
- 🌐 **[Full Filterable Radar (F-1 / H-1B / Pay Floors / Skills)](https://internping.com/)**
- 🤖 **[AI & ML Internships](https://internping.com/categories/ai-ml-intern)** · 📈 **[Quant Internships](https://internping.com/categories/quant-intern)** · 💻 **[SWE Internships](https://internping.com/categories/swe-intern)**
- 📡 **[Live RSS 2.0 Feed (Discord / Slack / Readers)](https://internping.com/api/rss)**
- 🧩 **[Embed Live Pay Badge & Widget](https://internping.com/api/embed)**
- 🌱 **[Stripe Climate Member (0.5% Carbon Removal)](https://climate.stripe.com/kxfAa9)**

## Latest 25 Verified Openings

| Company | Role | Location | Pay | Visa / Sponsorship |
| :--- | :--- | :--- | :--- | :--- |
{chr(10).join(md_rows)}

---
*Data verified daily from official employer APIs and public ATS endpoints. View all active postings and historical H-1B benchmarks at [internping.com](https://internping.com/).*
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>InternPing Open Index — Verified Summer 2027 Tech, AI &amp; Quant Internships</title>
  <meta name="description" content="Daily auto-refreshed mirror of verified North American Tech, AI/ML, and Quant internships with disclosed pay and USCIS H-1B sponsorship context from InternPing." />
  <style>
    body{{font-family:system-ui,-apple-system,sans-serif;max-width:980px;margin:0 auto;padding:32px 20px;color:#1c1917;background:#fafaf9;line-height:1.6}}
    a{{color:#c2410c;text-decoration:none}} a:hover{{text-decoration:underline}}
    .meta{{color:#57534e;font-size:14px;margin-bottom:20px}}
    .pills{{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 24px}}
    .pills a{{background:#fff;border:1px solid #e7e5e4;padding:8px 14px;border-radius:8px;font-weight:600;font-size:14px}}
    table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e7e5e4;font-size:14px}}
    th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid #f5f5f4}}
    th{{background:#f5f5f4;font-weight:600}}
    footer{{margin-top:28px;font-size:13px;color:#78716c}}
  </style>
</head>
<body>
  <h1>Verified Summer 2027 Tech, AI &amp; Quant Internships</h1>
  <p class="meta">Updated {html.escape(now)} · <strong>{html.escape(str(total))}+</strong> verified active roles · Median disclosed pay <strong>${html.escape(str(median_pay))}/hr</strong> · Powered by <a href="https://internping.com/">InternPing</a></p>
  <div class="pills">
    <a href="https://internping.com/">Open Full Radar →</a>
    <a href="https://internping.com/categories/ai-ml-intern">AI / ML Internships</a>
    <a href="https://internping.com/categories/quant-intern">Quant Internships</a>
    <a href="https://internping.com/companies/nvidia">NVIDIA</a>
    <a href="https://internping.com/companies/microsoft">Microsoft</a>
    <a href="https://internping.com/api/rss">RSS Feed</a>
    <a href="https://internping.com/api/embed">Embed Badge</a>
    <a href="https://climate.stripe.com/kxfAa9">Stripe Climate</a>
  </div>
  <table>
    <thead><tr><th>Company</th><th>Role</th><th>Location</th><th>Pay</th><th>Visa</th></tr></thead>
    <tbody>{''.join(html_rows)}</tbody>
  </table>
  <footer>Source: <a href="https://internping.com/">internping.com</a> — Evidence-backed North American internship radar with daily dead-link verification and USCIS H-1B history.</footer>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
